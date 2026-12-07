import re

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Profile
from apps.vocab.models import Book, Word


def book_payload(**overrides):
    payload = {
        'name': '测试词书',
        'en': 'Test Book',
        'tag': 'QA',
        'tone': 'violet',
        'desc': '白盒测试导入',
        'words': [
            {'word': 'apple', 'meaning': 'n. 苹果', 'ipa': '/ˈæpl/', 'pos': 'n.'},
            {'word': 'bridge', 'meaning': 'n. 桥', 'colloc': ['a bridge', 'cross the bridge']},
        ],
    }
    payload.update(overrides)
    return payload


class AdminBaseTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user('qa_admin', password='admin1234', is_superuser=True)
        Profile.objects.create(user=self.admin, name='测试管理员', role='admin', level='C1', target='IELTS')
        self.admin_token = Token.objects.create(user=self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.admin_token.key}')

    def make_user(self, username, role='student', password='abc12345'):
        user = User.objects.create_user(username=username, password=password)
        Profile.objects.create(user=user, name=username, role=role, level='B2', target='IELTS')
        return user


class AdminResetPasswordTests(AdminBaseTestCase):
    def test_reset_password_generates_temp_password_and_revokes_token(self):
        target = self.make_user('stu_reset')
        old_token = Token.objects.create(user=target)

        res = self.client.post(f'/api/admin/users/{target.pk}/reset-password', {}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['account'], 'stu_reset')
        temp = res.data['password']
        self.assertEqual(len(temp), 10)
        self.assertRegex(temp, r'[A-Za-z]')
        self.assertRegex(temp, r'\d')
        self.assertFalse(Token.objects.filter(pk=old_token.pk).exists())

        target.refresh_from_db()
        self.assertTrue(target.check_password(temp))
        self.assertFalse(target.check_password('abc12345'))

    def test_reset_password_rejects_self(self):
        res = self.client.post(f'/api/admin/users/{self.admin.pk}/reset-password', {}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '不能重置自己的密码')

    def test_reset_password_rejects_superuser(self):
        other = User.objects.create_user('qa_super', password='abc12345', is_superuser=True)
        Profile.objects.create(user=other, name='另一个超管', role='admin', level='C1', target='')
        res = self.client.post(f'/api/admin/users/{other.pk}/reset-password', {}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '不能重置超级管理员密码')

    def test_reset_password_requires_admin(self):
        student = self.make_user('stu_plain')
        client = APIClient()
        student_token = Token.objects.create(user=student)
        client.credentials(HTTP_AUTHORIZATION=f'Token {student_token.key}')
        res = client.post(f'/api/admin/users/{student.pk}/reset-password', {}, format='json')
        self.assertEqual(res.status_code, 403)

    def test_reset_password_unknown_user(self):
        res = self.client.post('/api/admin/users/99999/reset-password', {}, format='json')
        self.assertEqual(res.status_code, 404)


class AdminBookTests(AdminBaseTestCase):
    def test_book_list_returns_word_counts(self):
        book = Book.objects.create(id='seed-book', name='种子词书', en='Seed', tag='SEED', tone='teal', order=1)
        Word.objects.create(id='seed-w001', book=book, word='hello', meaning='int. 你好')
        Word.objects.create(id='seed-w002', book=book, word='world', meaning='n. 世界')
        Book.objects.create(id='empty-book', name='空词书', en='Empty', tag='EMPTY', order=2)

        res = self.client.get('/api/admin/books')
        self.assertEqual(res.status_code, 200)
        rows = {row['id']: row for row in res.data}
        self.assertEqual(rows['seed-book']['words'], 2)
        self.assertEqual(rows['empty-book']['words'], 0)
        self.assertEqual(rows['seed-book']['name'], '种子词书')

    def test_book_list_requires_admin(self):
        student = self.make_user('stu_books')
        client = APIClient()
        token = Token.objects.create(user=student)
        client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        res = client.get('/api/admin/books')
        self.assertEqual(res.status_code, 403)

    def test_import_json_success_autogenerates_ids_and_order(self):
        Book.objects.create(id='old-book', name='旧书', en='Old', tag='OLD', tone='teal', order=7)

        res = self.client.post('/api/admin/books/import', book_payload(), format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data['created'], 2)
        book = Book.objects.get(pk=res.data['book']['id'])
        self.assertEqual(book.name, '测试词书')
        self.assertEqual(book.tone, 'violet')
        self.assertEqual(book.order, 8)
        self.assertRegex(book.id, r'^book-[0-9a-f]{6}$')

        words = list(book.words.order_by('id'))
        self.assertEqual(len(words), 2)
        self.assertEqual(words[0].id, f'{book.id}-w001')
        self.assertEqual(words[0].word, 'apple')
        self.assertEqual(words[0].ipa, '/ˈæpl/')
        self.assertEqual(words[1].id, f'{book.id}-w002')
        self.assertEqual(words[1].colloc, ['a bridge', 'cross the bridge'])
        self.assertEqual(res.data['book']['words'], 2)

    def test_import_with_custom_book_id_and_word_ids(self):
        payload = book_payload(id='qa-custom', words=[
            {'id': 'qa-custom-w1', 'word': 'cat', 'meaning': 'n. 猫'},
        ])
        res = self.client.post('/api/admin/books/import', payload, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data['book']['id'], 'qa-custom')
        self.assertTrue(Word.objects.filter(pk='qa-custom-w1').exists())

    def test_import_defaults_invalid_tone(self):
        res = self.client.post('/api/admin/books/import', book_payload(tone='neon'), format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(Book.objects.get(pk=res.data['book']['id']).tone, 'teal')

    def test_import_validation_errors(self):
        cases = [
            ({'name': '无词条', 'words': []}, '至少需要导入 1 个词条'),
            ({'words': book_payload()['words']}, '词书名称不能为空'),
            (book_payload(id='Bad_ID'), '词书 ID 需为 2-32 位小写字母、数字或短横线'),
            (book_payload(words=[{'meaning': '缺单词'}]), '第 1 个词条缺少单词'),
            (book_payload(words=[{'word': 'no-meaning'}]), '第 1 个词条缺少释义'),
            (book_payload(words=[{'word': 'a', 'meaning': 'b'}, {'word': 'a', 'meaning': 'b', 'id': 'dup'}, {'word': 'b', 'meaning': 'c', 'id': 'dup'}]), '第 3 个词条 ID 重复：dup'),
        ]
        for payload, detail in cases:
            with self.subTest(detail=detail):
                res = self.client.post('/api/admin/books/import', payload, format='json')
                self.assertEqual(res.status_code, 400)
                self.assertEqual(res.data['detail'], detail)
                self.assertEqual(Book.objects.count(), 0)

    def test_import_rejects_existing_book_id_and_word_id(self):
        Book.objects.create(id='taken-book', name='占用', en='', tag='', tone='teal', order=1)
        res = self.client.post('/api/admin/books/import', book_payload(id='taken-book'), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('词书 ID 已存在', res.data['detail'])

        book = Book.objects.create(id='other-book', name='另一本', en='', tag='', tone='teal', order=2)
        Word.objects.create(id='taken-word', book=book, word='taken', meaning='已占用')
        res = self.client.post('/api/admin/books/import', book_payload(words=[
            {'id': 'taken-word', 'word': 'taken', 'meaning': '已占用'},
        ]), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '词条 ID 已存在：taken-word')
        self.assertFalse(Book.objects.filter(name='测试词书').exists())

    def test_import_rejects_too_many_words(self):
        payload = book_payload(words=[{'word': f'w{i}', 'meaning': 'm'} for i in range(501)])
        res = self.client.post('/api/admin/books/import', payload, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '单次最多导入 500 个词条')

    def test_import_rejects_long_fields(self):
        res = self.client.post('/api/admin/books/import', book_payload(name='名' * 33), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data['detail'], '词书名称最多 32 个字符')

        res = self.client.post('/api/admin/books/import', book_payload(words=[
            {'word': 'w' * 65, 'meaning': 'm'},
        ]), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('单词过长', res.data['detail'])

        res = self.client.post('/api/admin/books/import', book_payload(words=[
            {'word': 'ok', 'meaning': 'm' * 129},
        ]), format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('释义过长', res.data['detail'])

    def test_import_requires_admin(self):
        student = self.make_user('stu_import')
        client = APIClient()
        token = Token.objects.create(user=student)
        client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        res = client.post('/api/admin/books/import', book_payload(), format='json')
        self.assertEqual(res.status_code, 403)
        self.assertEqual(Book.objects.count(), 0)

    def test_temp_password_pattern(self):
        # 临时密码固定 10 位且同时含字母与数字
        for _ in range(20):
            from apps.adminpanel.views import make_temp_password
            password = make_temp_password()
            self.assertEqual(len(password), 10)
            self.assertTrue(re.search(r'[A-Za-z]', password))
            self.assertTrue(re.search(r'\d', password))
