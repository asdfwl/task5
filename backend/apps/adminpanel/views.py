"""管理端视图。

职责：后台总览统计、用户管理（角色/状态/重置密码）、课程教师分配、社区帖子管理、
词书与词条导入/删除，以及学习报告（learning_report）与 Word 导出（learning_report_export）。
关键接口/模型：OverviewView、UserListView、UserDetailView、UserPasswordView、CourseListView、
CourseTeacherView、TeacherListView、PostListView、PostDetailView、BookAdminListView、
BookImportView、BookWordsImportView、BookDetailView、LearningReportView、LearningReportExportView
"""
import re
import secrets
from datetime import timedelta

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Avg, Count, Max, Q, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.community.models import Group, Post
from apps.courses.models import Course, Enrollment, Lesson
from apps.mq.models import MQTask
from apps.speaking.models import Attempt
from apps.vocab.models import Book, DayRecord, Word, WordProgress

from apps.accounts.models import Profile

from .permissions import IsAdminOrStudent, IsAdminRole


BOOK_ID_RE = re.compile(r'^[a-z0-9][a-z0-9-]{1,31}$')
MAX_IMPORT_WORDS = 500
TEMP_PASSWORD_LETTERS = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ'
TEMP_PASSWORD_DIGITS = '23456789'


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def role_of(user):
    profile = getattr(user, 'profile', None)
    return profile.role if profile else 'student'


def serialize_admin_user(user):
    profile = getattr(user, 'profile', None)
    return {
        'id': user.pk,
        'account': user.username,
        'name': profile.name if profile else user.username,
        'role': profile.role if profile else 'student',
        'level': profile.level if profile else '',
        'target': profile.target if profile else '',
        'active': user.is_active,
        'staff': user.is_staff,
        'dateJoined': timezone.localtime(user.date_joined).strftime('%Y-%m-%d'),
        'lastLogin': timezone.localtime(user.last_login).strftime('%m-%d %H:%M') if user.last_login else '',
        'learnedWords': user.learned_words,
        'enrollments': user.enrollment_count,
    }


# ---- 后台总览 ----


class OverviewView(APIView):
    """总览统计：用户、学习、内容、MQ 任务与近 7 天注册趋势（仅管理员）。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        now = timezone.now()
        week_ago = now - timedelta(days=7)
        today = timezone.localdate()

        role_counts = {}
        for role, n in Profile.objects.values('role').annotate(n=Count('id')).values_list('role', 'n'):
            role_counts[role] = n

        enrollments = list(Enrollment.objects.values_list('completed_lessons', flat=True))
        lessons_completed = sum(len(item or []) for item in enrollments)

        mq_counts = {row['status']: row['n'] for row in MQTask.objects.values('status').annotate(n=Count('id'))}
        done_today = MQTask.objects.filter(finished_at__date=today, status='done').count()

        trend_rows = (
            User.objects.filter(date_joined__date__gte=week_ago.date())
            .annotate(day=TruncDate('date_joined'))
            .values('day')
            .annotate(n=Count('id'))
        )
        trend_map = {row['day'].strftime('%Y-%m-%d'): row['n'] for row in trend_rows if row['day']}
        signup_trend = []
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            signup_trend.append({'date': day.strftime('%m-%d'), 'count': trend_map.get(day.strftime('%Y-%m-%d'), 0)})

        recent = (
            User.objects.select_related('profile').order_by('-date_joined')[:6]
        )
        recent_users = []
        for user in recent:
            profile = getattr(user, 'profile', None)
            recent_users.append({
                'id': user.pk,
                'account': user.username,
                'name': profile.name if profile else user.username,
                'role': profile.role if profile else 'student',
                'dateJoined': timezone.localtime(user.date_joined).strftime('%m-%d %H:%M'),
            })

        avg_score = Attempt.objects.aggregate(v=Avg('score'))['v'] or 0
        return Response({
            'users': {
                'total': User.objects.count(),
                'students': role_counts.get('student', 0),
                'teachers': role_counts.get('teacher', 0),
                'admins': role_counts.get('admin', 0),
                'new7d': User.objects.filter(date_joined__gte=week_ago).count(),
                'active7d': User.objects.filter(last_login__gte=week_ago).count(),
            },
            'learning': {
                'enrollments': len(enrollments),
                'lessonsCompleted': lessons_completed,
                'wordsLearned': WordProgress.objects.exclude(status='new').count(),
                'speakingAttempts': Attempt.objects.count(),
                'avgScore': round(avg_score, 1),
            },
            'content': {
                'courses': Course.objects.count(),
                'lessons': Lesson.objects.count(),
                'books': Book.objects.count(),
                'words': Word.objects.count(),
                'groups': Group.objects.count(),
                'posts': Post.objects.count(),
            },
            'mq': {
                'pending': mq_counts.get('pending', 0),
                'failed': mq_counts.get('failed', 0),
                'doneToday': done_today,
            },
            'signupTrend': signup_trend,
            'recentUsers': recent_users,
        })


# ---- 用户管理 ----


class UserListView(APIView):
    """用户列表：支持关键词（q）与角色（role）筛选，返回前 60 条（仅管理员）。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        q = (request.query_params.get('q') or '').strip()
        role = (request.query_params.get('role') or '').strip()
        queryset = User.objects.select_related('profile').annotate(
            learned_words=Count('word_progress', filter=~Q(word_progress__status='new')),
            enrollment_count=Count('enrollments', distinct=True),
        ).order_by('-date_joined')
        if q:
            queryset = queryset.filter(Q(username__icontains=q) | Q(profile__name__icontains=q))
        if role in ('student', 'teacher', 'admin'):
            queryset = queryset.filter(profile__role=role)
        return Response([serialize_admin_user(u) for u in queryset[:60]])


class UserDetailView(APIView):
    """修改用户：PATCH 设置角色（student/teacher）或启停状态，不能改自己或超管。"""

    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user.pk == request.user.pk:
            return error('不能修改自己的权限或状态')
        if user.is_superuser:
            return error('不能修改超级管理员账号')

        profile, _ = Profile.objects.get_or_create(user=user)
        if 'role' in request.data:
            role = request.data.get('role')
            if role not in ('student', 'teacher'):
                return error('角色只能设置为 student 或 teacher')
            profile.role = role
            profile.save(update_fields=['role'])
        if 'active' in request.data:
            user.is_active = bool(request.data.get('active'))
            user.save(update_fields=['is_active'])

        user.refresh_from_db()
        user.learned_words = user.word_progress.exclude(status='new').count()
        user.enrollment_count = user.enrollments.count()
        return Response({'user': serialize_admin_user(user)})


def make_temp_password():
    """生成 10 位临时密码，必含字母与数字。"""
    chars = [secrets.choice(TEMP_PASSWORD_LETTERS) for _ in range(7)]
    chars += [secrets.choice(TEMP_PASSWORD_DIGITS) for _ in range(3)]
    secrets.SystemRandom().shuffle(chars)
    return ''.join(chars)


class UserPasswordView(APIView):
    """管理员重置用户密码：生成随机临时密码并展示一次。"""

    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user.pk == request.user.pk:
            return error('不能重置自己的密码')
        if user.is_superuser:
            return error('不能重置超级管理员密码')

        password = make_temp_password()
        user.set_password(password)
        user.save(update_fields=['password'])
        # 旧登录态全部失效，用户需用临时密码重新登录
        Token.objects.filter(user=user).delete()
        profile = getattr(user, 'profile', None)
        return Response({
            'id': user.pk,
            'account': user.username,
            'name': profile.name if profile else user.username,
            'password': password,
        })


# ---- 课程与教师管理 ----


class CourseListView(APIView):
    """课程列表：含课时数、选课人数与平均完成进度（仅管理员）。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        courses = Course.objects.annotate(
            lesson_count=Count('units__lessons', distinct=True),
            enrollment_count=Count('enrollments', distinct=True),
        ).order_by('-learners')
        payload = []
        for course in courses:
            progresses = [e.progress() for e in course.enrollments.all()]
            payload.append({
                'slug': course.slug,
                'title': course.title,
                'badge': course.badge,
                'teacher': course.teacher_name,
                'teacherId': course.teacher_id,
                'teacherAccount': course.teacher.username if course.teacher else '',
                'lessons': course.lesson_count or course.lessons_total,
                'learners': course.learners,
                'enrollments': course.enrollment_count,
                'avgProgress': round(sum(progresses) / len(progresses)) if progresses else 0,
            })
        return Response(payload)


class CourseTeacherView(APIView):
    """分配课程主讲教师：PATCH 传 teacherId；置空则清空课程教师信息。"""

    permission_classes = [IsAdminRole]

    def patch(self, request, slug):
        course = get_object_or_404(Course, slug=slug)
        teacher_id = request.data.get('teacherId')
        if teacher_id in (None, '', 0):
            course.teacher = None
            course.teacher_name = ''
            course.teacher_title = ''
            course.save(update_fields=['teacher', 'teacher_name', 'teacher_title'])
            return Response({'slug': course.slug, 'teacherId': None, 'teacher': '', 'teacherAccount': ''})

        teacher = get_object_or_404(User, pk=teacher_id)
        if role_of(teacher) not in ('teacher', 'admin'):
            return error('只能分配给教师或管理员账号')
        profile = getattr(teacher, 'profile', None)
        course.teacher = teacher
        course.teacher_name = profile.name if profile else teacher.username
        fields = ['teacher', 'teacher_name']
        if not course.teacher_title:
            # 课程被清空过教师时职称会一起清空，重新分配时补默认值
            course.teacher_title = '主讲教师'
            fields.append('teacher_title')
        course.save(update_fields=fields)
        return Response({
            'slug': course.slug,
            'teacherId': teacher.pk,
            'teacher': course.teacher_name,
            'teacherAccount': teacher.username,
        })


class TeacherListView(APIView):
    """教师列表：返回教师/管理员账号及其授课数量（仅管理员）。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        users = (
            User.objects.select_related('profile')
            .filter(profile__role__in=['teacher', 'admin'], is_active=True)
            .order_by('profile__name')
        )
        return Response([
            {
                'id': user.pk,
                'account': user.username,
                'name': getattr(user.profile, 'name', user.username),
                'role': role_of(user),
                'courses': user.teaching_courses.count(),
            }
            for user in users
        ])


# ---- 社区内容管理 ----


class PostListView(APIView):
    """帖子列表：最近 30 条社区帖子及点赞数（仅管理员）。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        posts = Post.objects.select_related('group').annotate(like_count=Count('likes')).order_by('-created_at')[:30]
        return Response([
            {
                'id': post.pk,
                'group': post.group.name,
                'groupId': post.group_id,
                'name': post.author_name,
                'text': post.text,
                'likes': post.likes_base + post.like_count,
                'createdAt': timezone.localtime(post.created_at).strftime('%m-%d %H:%M'),
            }
            for post in posts
        ])


class PostDetailView(APIView):
    """帖子管理：DELETE 删除指定帖子。"""

    permission_classes = [IsAdminRole]

    def delete(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        post.delete()
        return Response(status=204)


# ---- 词书管理 ----


BOOK_TONES = ('teal', 'lime', 'violet', 'amber', 'sky', 'rose')


def serialize_admin_book(book):
    word_total = getattr(book, 'word_total', None)
    return {
        'id': book.id,
        'name': book.name,
        'en': book.en,
        'tag': book.tag,
        'tone': book.tone,
        'desc': book.desc,
        'order': book.order,
        'words': word_total if word_total is not None else book.words.count(),
    }


class BookAdminListView(APIView):
    """词书列表：返回全部词书及词条总数（管理员或学员）。"""

    permission_classes = [IsAdminOrStudent]

    def get(self, request):
        books = Book.objects.annotate(word_total=Count('words')).order_by('order', 'id')
        return Response([serialize_admin_book(book) for book in books])


class BookImportView(APIView):
    """导入词书：接收 JSON，校验后创建词书与词条。"""

    permission_classes = [IsAdminOrStudent]

    def post(self, request):
        payload = request.data
        if not isinstance(payload, dict):
            return error('导入内容必须是 JSON 对象')

        name = str(payload.get('name') or '').strip()
        if not name:
            return error('词书名称不能为空')
        if len(name) > 32:
            return error('词书名称最多 32 个字符')

        book_id = str(payload.get('id') or '').strip().lower()
        if book_id:
            if not BOOK_ID_RE.match(book_id):
                return error('词书 ID 需为 2-32 位小写字母、数字或短横线')
            if Book.objects.filter(pk=book_id).exists():
                return error('词书 ID 已存在，请换一个 ID')
        else:
            book_id = f'book-{secrets.token_hex(3)}'

        en = str(payload.get('en') or '').strip()[:64]
        tag = str(payload.get('tag') or '').strip()[:64]
        desc = str(payload.get('desc') or '').strip()
        tone = str(payload.get('tone') or '').strip()
        if tone not in BOOK_TONES:
            tone = 'teal'

        raw_words = payload.get('words')
        if not isinstance(raw_words, list) or not raw_words:
            return error('至少需要导入 1 个词条')
        if len(raw_words) > MAX_IMPORT_WORDS:
            return error(f'单次最多导入 {MAX_IMPORT_WORDS} 个词条')

        words = []
        seen_ids = set()
        for index, item in enumerate(raw_words, start=1):
            if not isinstance(item, dict):
                return error(f'第 {index} 个词条格式不正确')

            word_text = str(item.get('word') or '').strip()
            meaning = str(item.get('meaning') or '').strip()
            if not word_text:
                return error(f'第 {index} 个词条缺少单词')
            if len(word_text) > 64:
                return error(f'第 {index} 个词条单词过长（最多 64 字符）')
            if not meaning:
                return error(f'第 {index} 个词条缺少释义')
            if len(meaning) > 128:
                return error(f'第 {index} 个词条释义过长（最多 128 字符）')

            word_id = str(item.get('id') or '').strip()
            if not word_id:
                word_id = f'{book_id}-w{index:03d}'
            if len(word_id) > 64:
                return error(f'第 {index} 个词条 ID 过长（最多 64 字符）')
            if word_id in seen_ids:
                return error(f'第 {index} 个词条 ID 重复：{word_id}')
            seen_ids.add(word_id)

            colloc = item.get('colloc')
            if isinstance(colloc, str):
                colloc = [part.strip() for part in colloc.split(',') if part.strip()]
            if not isinstance(colloc, list):
                colloc = []
            colloc = [str(part)[:32] for part in colloc][:8]

            words.append(Word(
                id=word_id,
                word=word_text,
                ipa=str(item.get('ipa') or '').strip()[:64],
                pos=str(item.get('pos') or '').strip()[:32],
                meaning=meaning,
                en=str(item.get('en') or '').strip()[:128],
                example=str(item.get('example') or '').strip(),
                cn=str(item.get('cn') or '').strip(),
                mnemonic=str(item.get('mnemonic') or '').strip(),
                colloc=colloc,
                scene=str(item.get('scene') or '').strip()[:32],
                tone=str(item.get('tone') or tone).strip()[:16],
            ))

        existing = set(Word.objects.filter(pk__in=seen_ids).values_list('id', flat=True))
        if existing:
            return error(f'词条 ID 已存在：{sorted(existing)[0]}')

        max_order = Book.objects.order_by('-order').values_list('order', flat=True).first() or 0
        with transaction.atomic():
            book = Book.objects.create(
                id=book_id, name=name, en=en, tag=tag, tone=tone, desc=desc, order=max_order + 1,
            )
            for word in words:
                word.book = book
            Word.objects.bulk_create(words)

        return Response(
            {'book': serialize_admin_book(book), 'created': len(words)},
            status=201,
        )


class BookWordsImportView(APIView):
    """向已有词书追加词条：按单词去重，重复词条跳过。"""

    permission_classes = [IsAdminOrStudent]

    def post(self, request, book_id):
        book = get_object_or_404(Book, pk=book_id)
        payload = request.data
        if not isinstance(payload, dict):
            return error('导入内容必须是 JSON 对象')

        raw_words = payload.get('words')
        if not isinstance(raw_words, list) or not raw_words:
            return error('至少需要追加 1 个词条')
        if len(raw_words) > MAX_IMPORT_WORDS:
            return error(f'单次最多追加 {MAX_IMPORT_WORDS} 个词条')

        existing_words = {
            text.lower() for text in Word.objects.filter(book=book).values_list('word', flat=True)
        }
        existing_ids = set(Word.objects.values_list('id', flat=True))
        prefix = f'{book.id}-w'
        next_seq = 1
        for word_pk in Word.objects.filter(book=book, id__startswith=prefix).values_list('id', flat=True):
            suffix = word_pk[len(prefix):]
            if suffix.isdigit():
                next_seq = max(next_seq, int(suffix) + 1)

        words = []
        skipped = 0
        for index, item in enumerate(raw_words, start=1):
            if not isinstance(item, dict):
                return error(f'第 {index} 个词条格式不正确')

            word_text = str(item.get('word') or '').strip()
            meaning = str(item.get('meaning') or '').strip()
            if not word_text:
                return error(f'第 {index} 个词条缺少单词')
            if len(word_text) > 64:
                return error(f'第 {index} 个词条单词过长（最多 64 字符）')
            if not meaning:
                return error(f'第 {index} 个词条缺少释义')
            if len(meaning) > 128:
                return error(f'第 {index} 个词条释义过长（最多 128 字符）')

            key = word_text.lower()
            if key in existing_words:
                skipped += 1
                continue
            existing_words.add(key)

            colloc = item.get('colloc')
            if isinstance(colloc, str):
                colloc = [part.strip() for part in colloc.split(',') if part.strip()]
            if not isinstance(colloc, list):
                colloc = []
            colloc = [str(part)[:32] for part in colloc][:8]

            word_id = str(item.get('id') or '').strip()
            if not word_id:
                while f'{prefix}{next_seq:03d}' in existing_ids:
                    next_seq += 1
                word_id = f'{prefix}{next_seq:03d}'
                next_seq += 1
            if len(word_id) > 64:
                return error(f'第 {index} 个词条 ID 过长（最多 64 字符）')
            if word_id in existing_ids:
                return error(f'第 {index} 个词条 ID 已存在：{word_id}')
            existing_ids.add(word_id)

            words.append(Word(
                id=word_id,
                book=book,
                word=word_text,
                ipa=str(item.get('ipa') or '').strip()[:64],
                pos=str(item.get('pos') or '').strip()[:32],
                meaning=meaning,
                en=str(item.get('en') or '').strip()[:128],
                example=str(item.get('example') or '').strip(),
                cn=str(item.get('cn') or '').strip(),
                mnemonic=str(item.get('mnemonic') or '').strip(),
                colloc=colloc,
                scene=str(item.get('scene') or '').strip()[:32],
                tone=str(item.get('tone') or book.tone).strip()[:16],
            ))

        if words:
            with transaction.atomic():
                Word.objects.bulk_create(words)

        return Response(
            {
                'book': serialize_admin_book(book),
                'added': len(words),
                'skipped': skipped,
            },
            status=201,
        )


class BookDetailView(APIView):
    """删除词书：词条与相关学习记录随级联删除。"""

    permission_classes = [IsAdminOrStudent]

    def delete(self, request, book_id):
        book = Book.objects.filter(pk=book_id).first()
        if not book:
            return error('词书不存在', status=404)
        name = book.name
        book.delete()
        return Response({'deleted': book_id, 'name': name})


# ---- 学习报告 ----


ROLE_LABELS = {'student': '学员', 'teacher': '教师', 'admin': '管理员'}


def build_learning_rows():
    """汇总所有用户的学习数据，供后台表格与 Word 导出共用。"""
    day_map = {
        row['user_id']: row
        for row in DayRecord.objects.values('user_id').annotate(
            seconds=Sum('seconds'),
            answered=Sum('answered'),
            correct=Sum('correct'),
            last_date=Max('date'),
        )
    }
    word_map = {
        row['user_id']: row
        for row in WordProgress.objects.exclude(status='new').values('user_id').annotate(
            learned=Count('id'),
            known=Count('id', filter=Q(status='known')),
        )
    }
    attempt_map = {
        row['user_id']: row
        for row in Attempt.objects.values('user_id').annotate(
            attempts=Count('id'),
            avg_score=Avg('score'),
            last_at=Max('created_at'),
        )
    }

    enroll_map = {}
    for enrollment in Enrollment.objects.select_related('course'):
        item = enroll_map.setdefault(enrollment.user_id, {'count': 0, 'lessons': 0})
        item['count'] += 1
        item['lessons'] += len(enrollment.completed_lessons or [])

    rows = []
    for user in User.objects.select_related('profile'):
        profile = getattr(user, 'profile', None)
        day = day_map.get(user.pk, {})
        words = word_map.get(user.pk, {})
        speaking = attempt_map.get(user.pk, {})
        enroll = enroll_map.get(user.pk, {})
        answered = day.get('answered') or 0
        correct = day.get('correct') or 0
        accuracy = round(correct / answered * 100) if answered else 0

        last_dates = []
        if user.last_login:
            last_dates.append(timezone.localtime(user.last_login).date())
        if day.get('last_date'):
            last_dates.append(day['last_date'])
        if speaking.get('last_at'):
            last_dates.append(timezone.localtime(speaking['last_at']).date())

        rows.append({
            'id': user.pk,
            'account': user.username,
            'name': profile.name if profile else user.username,
            'role': profile.role if profile else 'student',
            'level': profile.level if profile else '',
            'target': profile.target if profile else '',
            'active': user.is_active,
            'learnedWords': words.get('learned') or 0,
            'knownWords': words.get('known') or 0,
            'studyMinutes': (day.get('seconds') or 0) // 60,
            'answered': answered,
            'correct': correct,
            'accuracy': accuracy,
            'lessonsCompleted': enroll.get('lessons', 0),
            'enrollments': enroll.get('count', 0),
            'speakingAttempts': speaking.get('attempts') or 0,
            'speakingAvg': round(speaking.get('avg_score') or 0),
            'lastActive': max(last_dates).isoformat() if last_dates else '',
        })

    rows.sort(key=lambda item: (-item['studyMinutes'], -item['learnedWords'], item['account']))
    return rows


class LearningReportView(APIView):
    """学习报告：返回全部学员的学习数据汇总表（仅管理员）。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        rows = [row for row in build_learning_rows() if row['role'] == 'student']
        return Response({
            'generatedAt': timezone.localtime().strftime('%Y-%m-%d %H:%M'),
            'totalUsers': len(rows),
            'rows': rows,
        })


class LearningReportExportView(APIView):
    """导出所有用户学习情况汇总为可编辑的 .docx。"""

    permission_classes = [IsAdminRole]

    def get(self, request):
        from io import BytesIO
        from urllib.parse import quote

        from django.http import HttpResponse
        from docx import Document
        from docx.enum.section import WD_ORIENT
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Cm, Pt, RGBColor

        rows = build_learning_rows()
        user_ids = request.query_params.get('userIds') or request.query_params.get('userId')
        role = request.query_params.get('role')
        if user_ids:
            try:
                ids = {int(part) for part in user_ids.split(',') if part.strip()}
            except (TypeError, ValueError):
                return error('userIds 需为逗号分隔的数字')
            rows = [row for row in rows if row['id'] in ids]
            if not rows:
                return error('所选用户不存在或暂无学习数据', status=404)
        elif role in ('student', 'teacher', 'admin'):
            rows = [row for row in rows if row['role'] == role]
        if not rows:
            return error('暂无可导出的用户数据', status=404)

        now = timezone.localtime()
        total_minutes = sum(row['studyMinutes'] for row in rows)
        total_words = sum(row['learnedWords'] for row in rows)
        answered = sum(row['answered'] for row in rows)
        correct = sum(row['correct'] for row in rows)
        avg_accuracy = round(correct / answered * 100) if answered else 0
        single = rows[0] if len(rows) == 1 and user_ids else None
        if single:
            title_text = f'{single["name"]} 学习情况报告'
        elif user_ids:
            title_text = f'已选 {len(rows)} 名学员学习情况报告'
        else:
            title_text = '用户学习情况汇总报告'
        if single:
            meta_text = (
                f'账号：{single["account"]}  ·  角色：{ROLE_LABELS.get(single["role"], single["role"])}  ·  '
                f'水平：{single["level"] or "—"}  ·  生成时间：{now.strftime("%Y-%m-%d %H:%M")}'
            )
        else:
            meta_text = (
                f'生成时间：{now.strftime("%Y-%m-%d %H:%M")}  ·  共 {len(rows)} 名用户  ·  '
                f'累计学习 {total_minutes} 分钟  ·  已学词汇 {total_words} 个  ·  平均正确率 {avg_accuracy}%'
            )

        doc = Document()
        style = doc.styles['Normal']
        style.font.name = 'Microsoft YaHei'
        style.font.size = Pt(10)
        style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

        section = doc.sections[0]
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width, section.page_height = section.page_height, section.page_width
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)

        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run(title_text)
        run.bold = True
        run.font.size = Pt(18)
        run.font.color.rgb = RGBColor(0x12, 0x26, 0x3A)
        run.font.name = 'Microsoft YaHei'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

        meta = doc.add_paragraph()
        meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        meta_run = meta.add_run(meta_text)
        meta_run.font.size = Pt(9)
        meta_run.font.color.rgb = RGBColor(0x5B, 0x6C, 0x79)

        headers = ['序号', '姓名', '账号', '角色', '等级', '已学词汇', '学习时长(分钟)',
                   '答题数', '正确率', '完成课时', '跟读次数', '跟读均分', '最近活跃']
        widths = [Cm(1.2), Cm(2.2), Cm(3.2), Cm(1.5), Cm(1.3), Cm(1.8), Cm(2.4),
                  Cm(1.6), Cm(1.6), Cm(1.8), Cm(1.8), Cm(1.8), Cm(2.4)]

        table = doc.add_table(rows=1, cols=len(headers))
        table.style = 'Table Grid'
        table.autofit = False
        header_cells = table.rows[0].cells
        for index, text in enumerate(headers):
            cell = header_cells[index]
            cell.width = widths[index]
            cell.text = ''
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cell_run = paragraph.add_run(text)
            cell_run.bold = True
            cell_run.font.size = Pt(8.5)
            cell_run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            cell_run.font.name = 'Microsoft YaHei'
            cell_run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
            shading = OxmlElement('w:shd')
            shading.set(qn('w:val'), 'clear')
            shading.set(qn('w:fill'), '12263A')
            cell._tc.get_or_add_tcPr().append(shading)

        for index, row in enumerate(rows, start=1):
            cells = table.add_row().cells
            values = [
                str(index), row['name'], row['account'], ROLE_LABELS.get(row['role'], row['role']),
                row['level'] or '—', str(row['learnedWords']), str(row['studyMinutes']),
                str(row['answered']), f"{row['accuracy']}%", str(row['lessonsCompleted']),
                str(row['speakingAttempts']), str(row['speakingAvg']), row['lastActive'] or '—',
            ]
            for cell_index, value in enumerate(values):
                cell = cells[cell_index]
                cell.width = widths[cell_index]
                cell.text = ''
                paragraph = cell.paragraphs[0]
                if cell_index in (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cell_run = paragraph.add_run(value)
                cell_run.font.size = Pt(8.5)
                cell_run.font.name = 'Microsoft YaHei'
                cell_run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

        note = doc.add_paragraph()
        note_run = note.add_run('说明：学习时长为累计学习秒数折算，正确率来自词汇练习答题记录，完成课时按已报名课程的已勾选课时统计。')
        note_run.font.size = Pt(8)
        note_run.font.color.rgb = RGBColor(0x8A, 0x96, 0xA1)

        buffer = BytesIO()
        doc.save(buffer)
        if single:
            filename_text = f'学习情况报告_{single["name"]}_{now.strftime("%Y%m%d")}.docx'
        elif user_ids:
            filename_text = f'学习情况报告_已选{len(rows)}人_{now.strftime("%Y%m%d")}.docx'
        else:
            filename_text = f'学习情况汇总_{now.strftime("%Y%m%d")}.docx'
        filename = quote(filename_text)
        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        )
        response['Content-Disposition'] = f"attachment; filename*=UTF-8''{filename}"
        return response
