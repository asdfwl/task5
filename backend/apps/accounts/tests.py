from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import EmailCode, Profile


class RegisterEmailCodeTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def make_code(self, email, code='123456', purpose='register', expired=False):
        return EmailCode.objects.create(
            email=email,
            code=code,
            purpose=purpose,
            expires_at=timezone.now() + (timedelta(minutes=-1) if expired else timedelta(minutes=10)),
        )

    def register_payload(self, email, **overrides):
        payload = {
            'name': '测试学员',
            'email': email,
            'code': '123456',
            'password': 'abc12345',
            'level': 'B2',
            'target': 'IELTS',
        }
        payload.update(overrides)
        return payload

    def test_send_code_rejects_non_qq_email(self):
        res = self.client.post('/api/auth/email-code', {'email': 'user@gmail.com'}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('QQ 邮箱', res.data['detail'])

    def test_send_code_accepts_qq_email(self):
        res = self.client.post('/api/auth/email-code', {'email': 'Qa_User@QQ.com'}, format='json')
        self.assertEqual(res.status_code, 200)
        record = EmailCode.objects.get(email='qa_user@qq.com', purpose='register')
        self.assertRegex(record.code, r'^\d{6}$')

    def test_send_code_rejects_registered_email(self):
        user = User.objects.create_user(username='taken@qq.com', password='abc12345')
        Profile.objects.create(user=user, name='已注册', level='B2', target='IELTS')
        res = self.client.post('/api/auth/email-code', {'email': 'taken@qq.com'}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '该邮箱已被注册，请直接登录')

    def test_register_rejects_non_qq_email_even_with_valid_code(self):
        self.make_code('user@gmail.com')
        res = self.client.post('/api/auth/register', self.register_payload('user@gmail.com'), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('QQ 邮箱', res.data['detail'])
        self.assertFalse(User.objects.filter(username='user@gmail.com').exists())

    def test_register_success_consumes_code(self):
        record = self.make_code('new_user@qq.com')
        res = self.client.post('/api/auth/register', self.register_payload('new_user@qq.com'), format='json')
        self.assertEqual(res.status_code, 200)
        self.assertIn('token', res.data)
        user = User.objects.get(username='new_user@qq.com')
        self.assertEqual(user.profile.name, '测试学员')
        record.refresh_from_db()
        self.assertTrue(record.used)

    def test_register_rejects_wrong_code(self):
        self.make_code('wrong_code@qq.com', code='654321')
        res = self.client.post(
            '/api/auth/register',
            self.register_payload('wrong_code@qq.com', code='111111'),
            format='json',
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '验证码不正确')

    def test_register_rejects_expired_code(self):
        self.make_code('expired@qq.com', expired=True)
        res = self.client.post('/api/auth/register', self.register_payload('expired@qq.com'), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '验证码已过期，请重新获取')

    def test_register_rejects_weak_password(self):
        self.make_code('weakpw@qq.com')
        res = self.client.post(
            '/api/auth/register',
            self.register_payload('weakpw@qq.com', password='abcdefgh'),
            format='json',
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '密码需同时包含字母和数字')


class PasswordResetTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='reset_me@qq.com', password='old12345', email='reset_me@qq.com')
        Profile.objects.create(user=self.user, name='重置用户', level='B2', target='IELTS')
        self.token, _ = Token.objects.get_or_create(user=self.user)

    def request_code(self, email='reset_me@qq.com'):
        res = self.client.post('/api/auth/password-code', {'email': email}, format='json')
        self.assertEqual(res.status_code, 200)
        return EmailCode.objects.filter(email=email, purpose='reset').latest('created_at')

    def test_password_code_unknown_email_rejected(self):
        res = self.client.post('/api/auth/password-code', {'email': 'nobody@qq.com'}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '该邮箱尚未注册')

    def test_reset_flow_invalidates_old_password_and_token(self):
        record = self.request_code()
        res = self.client.post(
            '/api/auth/password-reset',
            {'email': 'reset_me@qq.com', 'code': record.code, 'password': 'newpass123'},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data['reset'])

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpass123'))
        self.assertFalse(self.user.check_password('old12345'))
        self.assertFalse(Token.objects.filter(user=self.user).exists())

        login_ok = self.client.post(
            '/api/auth/login',
            {'account': 'reset_me@qq.com', 'password': 'newpass123'},
            format='json',
        )
        self.assertEqual(login_ok.status_code, 200)

        login_old = self.client.post(
            '/api/auth/login',
            {'account': 'reset_me@qq.com', 'password': 'old12345'},
            format='json',
        )
        self.assertEqual(login_old.status_code, 400)

        record.refresh_from_db()
        self.assertTrue(record.used)

        # 同一验证码不可重复使用
        again = self.client.post(
            '/api/auth/password-reset',
            {'email': 'reset_me@qq.com', 'code': record.code, 'password': 'another123'},
            format='json',
        )
        self.assertEqual(again.status_code, 400)
        self.assertEqual(again.data['detail'], '验证码不正确')

    def test_reset_rejects_weak_password(self):
        record = self.request_code()
        res = self.client.post(
            '/api/auth/password-reset',
            {'email': 'reset_me@qq.com', 'code': record.code, 'password': '12345678'},
            format='json',
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '密码需同时包含字母和数字')

    def test_reset_rejects_bad_code_format(self):
        res = self.client.post(
            '/api/auth/password-reset',
            {'email': 'reset_me@qq.com', 'code': 'abc', 'password': 'newpass123'},
            format='json',
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '请输入 6 位邮箱验证码')
