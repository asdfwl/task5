"""账号与鉴权视图。

职责：注册（QQ 邮箱 + 验证码）、登录/登出、找回密码、当前用户资料维护；验证码通过 MQ 异步投递邮件。
关键接口/模型：RegisterView、LoginView、LogoutView、MeView、SendEmailCodeView、PasswordCodeView、PasswordResetView
"""
import logging
import re
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mq.services import enqueue

from .models import EmailCode, Profile
from .serializers import serialize_user

LEVELS = {'A1', 'A2', 'B1', 'B2', 'C1'}
TARGETS = {'IELTS', 'TOEFL', 'CET-4', 'CET-6', '考研英语', 'BEC', '日常口语', '职场英语'}
PASSWORD_RE = re.compile(r'[A-Za-z]')
DIGIT_RE = re.compile(r'\d')
CODE_TTL = timedelta(minutes=10)
CODE_COOLDOWN = 60  # 同一邮箱两次获取验证码的最小间隔（秒）
QQ_DOMAIN = 'qq.com'

logger = logging.getLogger('accounts')


# ---- 公共工具函数 ----


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def normalize_email(raw):
    """返回规范化邮箱（小写），非法时返回 None。"""
    email = (raw or '').strip().lower()
    if not email:
        return None
    try:
        validate_email(email)
    except ValidationError:
        return None
    return email


def is_qq_email(email):
    """注册仅允许 QQ 邮箱。"""
    return email.rsplit('@', 1)[-1].lower() == QQ_DOMAIN


def password_error(password):
    """密码规则：至少 8 位且同时包含字母和数字。"""
    if len(password) < 8:
        return '密码至少 8 位'
    if not PASSWORD_RE.search(password) or not DIGIT_RE.search(password):
        return '密码需同时包含字母和数字'
    return None


def _send_via_brevo(to_email, subject, body):
    """通过 Brevo HTTPS API 发信（PA 免费版封 SMTP，必须走 HTTPS）。成功返回 None，失败返回错误串。"""
    import json
    import urllib.error
    import urllib.request
    html = (
        '<html><body><pre style="font-size:14px;line-height:1.7;font-family:Arial">'
        + body.replace('\n', '<br>')
        + '</pre></body></html>'
    )
    payload = {
        'sender': {'name': settings.BREVO_FROM_NAME, 'email': settings.BREVO_FROM_EMAIL},
        'to': [{'email': to_email}],
        'subject': subject,
        'htmlContent': html,
    }
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        'https://api.brevo.com/v3/smtp/email',
        data=data,
        headers={
            'api-key': settings.BREVO_API_KEY,
            'Content-Type': 'application/json',
            'accept': 'application/json',
        },
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            resp.read()
            return None
    except urllib.error.HTTPError as e:
        try:
            detail = e.read().decode('utf-8', 'ignore')
        except Exception:
            detail = ''
        logger.error('Brevo 发送失败 HTTP %s -> %s: %s', e.code, to_email, detail[:200])
        return '邮件发送失败，请稍后重试'
    except Exception:
        logger.exception('Brevo 发送异常 -> %s', to_email)
        return '邮件发送失败，请稍后重试'


def deliver_code_email(email, code, purpose):
    """同步发送验证码邮件，返回错误信息（None 表示成功）。优先 Brevo，其次 SMTP（本地）。"""
    action = '注册' if purpose == 'register' else '重置密码'
    subject = f'【LinguaBridge】{action}验证码'
    body = (
        f'您好！\n\n'
        f'您正在{action} LinguaBridge 账号，本次验证码为：{code}\n'
        f'验证码 10 分钟内有效，且仅可使用一次，请勿泄露给他人。\n'
        f'如非本人操作，请忽略本邮件。\n\n'
        f'—— LinguaBridge 英语学习平台'
    )
    try:
        if settings.USE_BREVO:
            err = _send_via_brevo(email, subject, body)
            if err is None:
                logger.info('验证码邮件已发送（Brevo）-> %s (%s)', email, purpose)
            return err
        if settings.EMAIL_DELIVERY_READY:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
            logger.info('验证码邮件已发送（SMTP）-> %s (%s)', email, purpose)
            return None
        return '邮件服务未配置，请联系管理员'
    except Exception:
        logger.exception('验证码邮件发送失败 -> %s', email)
        return '邮件发送失败，请稍后重试'


def issue_email_code(email, purpose):
    """生成验证码并同步发送邮件，返回 (record, error_message)。"""
    last = EmailCode.objects.filter(email=email, purpose=purpose, used=False).first()
    if last and (timezone.now() - last.created_at).total_seconds() < CODE_COOLDOWN:
        remain = CODE_COOLDOWN - int((timezone.now() - last.created_at).total_seconds())
        return None, f'请 {max(remain, 1)} 秒后再获取验证码'
    code = f'{secrets.randbelow(900000) + 100000}'
    record = EmailCode.objects.create(
        email=email,
        code=code,
        purpose=purpose,
        expires_at=timezone.now() + CODE_TTL,
    )
    if settings.EMAIL_CODE_INLINE:
        logger.info('验证码内联返回（EMAIL_CODE_INLINE）-> %s (%s)', email, purpose)
        return record, None
    if settings.USE_BREVO or settings.EMAIL_DELIVERY_READY:
        err = deliver_code_email(email, code, purpose)
        return record, err
    if settings.DEBUG:
        # 本地联调：未配置 SMTP 时把验证码回传，不报错
        logger.info('邮件服务未配置（本地联调），验证码：%s -> %s (%s)', email, code, purpose)
        return record, None
    return record, '邮件服务未配置，请联系管理员'


def code_payload(record):
    payload = {'sent': True, 'expiresIn': int(CODE_TTL.total_seconds())}
    # 未配置真实邮件服务或开启内联模式时，把验证码回给前端显示
    if settings.EMAIL_CODE_INLINE or (
        settings.DEBUG and not (settings.USE_BREVO or settings.EMAIL_DELIVERY_READY)
    ):
        payload['devCode'] = record.code
    return payload


def find_code(email, code, purpose):
    """校验 6 位验证码，返回 (record, error_message)。"""
    if not re.fullmatch(r'\d{6}', code or ''):
        return None, '请输入 6 位邮箱验证码'
    record = EmailCode.objects.filter(
        email=email, purpose=purpose, code=code, used=False
    ).first()
    if record is None:
        return None, '验证码不正确'
    if record.expires_at < timezone.now():
        return None, '验证码已过期，请重新获取'
    return record, None


# ---- 邮箱验证码 ----


class SendEmailCodeView(APIView):
    """注册验证码：校验 QQ 邮箱未被注册后下发 6 位验证码（参数：email）。"""

    permission_classes = [AllowAny]

    def post(self, request):
        email = normalize_email(request.data.get('email'))
        if not email:
            return error('请输入有效的邮箱地址')
        if not is_qq_email(email):
            return error('注册需使用 QQ 邮箱（@qq.com）')
        if User.objects.filter(username__iexact=email).exists():
            return error('该邮箱已被注册，请直接登录')

        record, msg = issue_email_code(email, 'register')
        if msg:
            return error(msg)
        return Response(code_payload(record))


class PasswordCodeView(APIView):
    """忘记密码：向已注册邮箱发送重置验证码。"""

    permission_classes = [AllowAny]

    def post(self, request):
        email = normalize_email(request.data.get('email'))
        if not email:
            return error('请输入有效的邮箱地址')
        if not User.objects.filter(username__iexact=email).exists():
            return error('该邮箱尚未注册')

        record, msg = issue_email_code(email, 'reset')
        if msg:
            return error(msg)
        return Response(code_payload(record))


class PasswordResetView(APIView):
    """忘记密码：校验验证码并重设密码，同时使旧登录态失效。"""

    permission_classes = [AllowAny]

    def post(self, request):
        email = normalize_email(request.data.get('email'))
        code = (request.data.get('code') or '').strip()
        password = request.data.get('password') or ''
        if not email:
            return error('请输入有效的邮箱地址')
        user = User.objects.filter(username__iexact=email).first()
        if user is None:
            return error('该邮箱尚未注册')
        pw_err = password_error(password)
        if pw_err:
            return error(pw_err)
        record, msg = find_code(email, code, 'reset')
        if msg:
            return error(msg)

        user.set_password(password)
        user.save(update_fields=['password'])
        Token.objects.filter(user=user).delete()
        record.used = True
        record.save(update_fields=['used'])
        return Response({'reset': True})


# ---- 注册 / 登录 / 登出 ----


class RegisterView(APIView):
    """用户注册：校验邮箱验证码、昵称/等级/目标/密码规则后创建账号并返回 token。"""

    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        email = normalize_email(data.get('email') or data.get('account'))
        code = (data.get('code') or '').strip()
        password = data.get('password') or ''
        name = (data.get('name') or '').strip()
        level = (data.get('level') or '').strip()
        target = (data.get('target') or '').strip()

        if not email:
            return error('请输入有效的邮箱地址')
        if not is_qq_email(email):
            return error('注册需使用 QQ 邮箱（@qq.com）')
        if not re.fullmatch(r'\d{6}', code):
            return error('请输入 6 位邮箱验证码')
        if not (1 <= len(name) <= 16):
            return error('昵称需为 1-16 个字符')
        if level not in LEVELS:
            return error('请选择当前英语水平')
        if target not in TARGETS:
            return error('请选择学习目标')
        pw_err = password_error(password)
        if pw_err:
            return error(pw_err)
        if User.objects.filter(username__iexact=email).exists():
            return error('该邮箱已被注册，请直接登录')

        record, msg = find_code(email, code, 'register')
        if msg:
            return error(msg)

        user = User.objects.create_user(username=email, password=password, email=email)
        Profile.objects.create(user=user, name=name, level=level, target=target)
        token, _ = Token.objects.get_or_create(user=user)
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        record.used = True
        record.save(update_fields=['used'])
        enqueue('user.registered', {'userId': user.pk, 'account': email, 'name': name})
        return Response({'token': token.key, 'user': serialize_user(user)})


class LoginView(APIView):
    """账号密码登录：按邮箱匹配用户并签发 DRF token（参数：account、password）。"""

    permission_classes = [AllowAny]

    def post(self, request):
        account = (request.data.get('account') or '').strip()
        password = request.data.get('password') or ''
        try:
            username = User.objects.get(username__iexact=account).username
        except User.DoesNotExist:
            return error('账号或密码错误')
        user = authenticate(username=username, password=password)
        if user is None:
            return error('账号或密码错误')
        token, _ = Token.objects.get_or_create(user=user)
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        return Response({'token': token.key, 'user': serialize_user(user)})


# ---- 当前用户资料 ----


class MeView(APIView):
    """当前用户：GET 返回资料，PATCH 修改昵称/等级/学习目标。"""

    def get(self, request):
        return Response({'user': serialize_user(request.user)})

    def patch(self, request):
        profile = request.user.profile
        name = str(request.data.get('name', profile.name)).strip()
        level = str(request.data.get('level', profile.level)).strip()
        target = str(request.data.get('target', profile.target)).strip()
        if not name:
            return Response({'detail': '昵称不能为空'}, status=400)
        if len(name) > 16:
            return Response({'detail': '昵称不能超过 16 个字符'}, status=400)
        if level not in ('A1', 'A2', 'B1', 'B2', 'C1', 'C2'):
            return Response({'detail': '等级无效'}, status=400)
        if len(target) > 64:
            return Response({'detail': '学习目标不能超过 64 个字符'}, status=400)
        profile.name = name
        profile.level = level
        profile.target = target
        profile.save(update_fields=['name', 'level', 'target'])
        return Response({'user': serialize_user(request.user)})


class LogoutView(APIView):
    """登出：删除当前用户的所有 token。"""

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=204)
