"""MQ 消息处理器。

职责：注册各 topic 的消费者处理函数（验证码邮件发送、注册欢迎、学习事件统计等）。
关键接口/模型：handle_email_verification 等 @register 装饰的处理函数
"""
import logging

from django.conf import settings
from django.core.mail import send_mail

from .registry import register

logger = logging.getLogger('mq')


def build_code_mail(code, purpose):
    action = '注册' if purpose == 'register' else '重置密码'
    subject = f'【LinguaBridge】{action}验证码'
    body = (
        f'您好！\n\n'
        f'您正在{action} LinguaBridge 账号，本次验证码为：{code}\n'
        f'验证码 10 分钟内有效，且仅可使用一次，请勿泄露给他人。\n'
        f'如非本人操作，请忽略本邮件。\n\n'
        f'—— LinguaBridge 英语学习平台'
    )
    return subject, body


@register('email.verification')
def handle_email_verification(payload):
    email = payload.get('email', '')
    code = payload.get('code', '')
    purpose = payload.get('purpose', 'register')
    if not settings.EMAIL_DELIVERY_READY:
        raise RuntimeError('SMTP 未配置：请在 backend/.env 设置 EMAIL_HOST_USER 与 EMAIL_HOST_PASSWORD')

    subject, body = build_code_mail(code, purpose)
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
    logger.info('验证码邮件已发送 -> %s (%s)', email, purpose)
    return f'验证码邮件已发送 -> {email}'


@register('user.registered')
def handle_user_registered(payload):
    account = payload.get('account', '')
    name = payload.get('name', '')
    logger.info('模拟发送欢迎邮件 -> %s (%s)', account, name)
    return f'欢迎邮件已发送(模拟) -> {account}'


@register('vocab.session_done')
def handle_vocab_session_done(payload):
    logger.info('词汇学习会话完成: %s', payload)
    return (
        f"词汇统计已更新(模拟) -> userId={payload.get('userId')}, "
        f"mode={payload.get('mode')}, total={payload.get('total')}, "
        f"correct={payload.get('correct')}"
    )


@register('course.lesson_completed')
def handle_lesson_completed(payload):
    logger.info('课程课时完成: %s', payload)
    return (
        f"课程进度统计已更新(模拟) -> userId={payload.get('userId')}, "
        f"slug={payload.get('slug')}, lessonId={payload.get('lessonId')}"
    )


@register('speaking.attempt_done')
def handle_speaking_attempt_done(payload):
    logger.info('口语跟读完成: %s', payload)
    return (
        f"口语练习统计已更新(模拟) -> userId={payload.get('userId')}, "
        f"sentenceId={payload.get('sentenceId')}, score={payload.get('score')}"
    )


@register('community.post_created')
def handle_community_post_created(payload):
    logger.info('学习小组留言发布: %s', payload)
    return (
        f"小组动态已同步(模拟) -> userId={payload.get('userId')}, "
        f"groupId={payload.get('groupId')}, postId={payload.get('postId')}"
    )


@register('report.plan_generated')
def handle_report_plan_generated(payload):
    logger.info('学习报告生成计划: %s', payload)
    return (
        f"学习计划已生成(模拟) -> userId={payload.get('userId')}, "
        f"count={payload.get('count')}"
    )
