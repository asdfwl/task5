"""学习看板视图。

职责：首页看板汇总（连续打卡、今日数据、计划、一周时长、学习统计）、全局搜索、计划任务管理。
关键接口/模型：DashboardView、SearchView、PlanListView、PlanToggleView
"""
from datetime import timedelta

from django.db import models
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.courses.models import Course, Enrollment
from apps.vocab.models import DayRecord, VocabState, Word, WordProgress

from .models import PlanTask

WEEK_LABELS = ['一', '二', '三', '四', '五', '六', '日']


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def serialize_task(task):
    return {'id': task.pk, 'title': task.title, 'meta': task.meta, 'done': task.done}


# ---- 首页看板 ----


class DashboardView(APIView):
    """看板汇总：连续打卡天数、今日学习数据、计划任务、近 7 天时长与总体统计。"""

    def get(self, request):
        user = request.user
        today = timezone.localdate()

        records = {
            r.date: r for r in DayRecord.objects.filter(user=user, date__gte=today - timedelta(days=60))
        }

        streak = 0
        cursor = today
        while cursor in records:
            streak += 1
            cursor -= timedelta(days=1)

        today_record = records.get(today)
        today_data = {
            'minutes': (today_record.seconds // 60) if today_record else 0,
            'words': (today_record.learned + today_record.reviewed) if today_record else 0,
            'answered': today_record.answered if today_record else 0,
            'correct': today_record.correct if today_record else 0,
        }

        plan = [serialize_task(t) for t in PlanTask.objects.filter(user=user)]

        week = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            record = records.get(day)
            week.append({
                'label': WEEK_LABELS[day.weekday()],
                'minutes': (record.seconds // 60) if record else 0,
            })

        state = VocabState.objects.filter(user=user).first()
        stats = {
            'wordsLearned': WordProgress.objects.filter(user=user).exclude(status='new').count(),
            # 仅统计已开始学习（至少完成 1 课时）的课程，只关注不算在学
            'coursesActive': Enrollment.objects.filter(user=user).exclude(completed_lessons=[]).count(),
            'xp': state.xp if state else 0,
        }

        return Response({
            'streak': streak,
            'today': today_data,
            'plan': plan,
            'week': week,
            'stats': stats,
        })


# ---- 全局搜索 ----


class SearchView(APIView):
    """全局搜索：课程 + 单词。关键词同时匹配标题、简介、单词与释义。"""

    def get(self, request):
        q = (request.query_params.get('q') or '').strip()
        if len(q) < 1:
            return Response({'courses': [], 'words': []})

        courses = Course.objects.filter(
            models.Q(title__icontains=q) | models.Q(desc__icontains=q) | models.Q(badge__icontains=q)
        )[:8]
        words = Word.objects.filter(
            models.Q(word__icontains=q) | models.Q(meaning__icontains=q) | models.Q(en__icontains=q)
        )[:10]

        return Response({
            'courses': [
                {'slug': c.slug, 'title': c.title, 'badge': c.badge, 'desc': c.desc[:60]}
                for c in courses
            ],
            'words': [
                {'id': w.id, 'word': w.word, 'pos': w.pos, 'meaning': w.meaning, 'bookId': w.book_id}
                for w in words
            ],
        })


# ---- 今日计划 ----


class PlanListView(APIView):
    """新增计划任务（参数：title 必填、meta 可选）。"""

    def post(self, request):
        title = (request.data.get('title') or '').strip()
        meta = (request.data.get('meta') or '').strip()
        if not title:
            return error('任务标题不能为空')
        max_order = PlanTask.objects.filter(user=request.user).count()
        task = PlanTask.objects.create(
            user=request.user, title=title, meta=meta, order=max_order,
        )
        return Response(serialize_task(task))


class PlanToggleView(APIView):
    """切换计划任务完成状态（参数：pk）。"""

    def post(self, request, pk):
        task = PlanTask.objects.filter(user=request.user, pk=pk).first()
        if task is None:
            return error('任务不存在', 404)
        task.done = not task.done
        task.save(update_fields=['done'])
        return Response(serialize_task(task))
