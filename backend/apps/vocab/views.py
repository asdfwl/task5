"""词汇视图。

职责：词书与词条浏览、学习状态维护（当前词书/每日目标）、
学词/复习会话生成（含选择题干扰项）与会话结果提交（更新进度与经验值，投递 MQ）。
关键接口/模型：BookListView、BookWordsView、StateView、SessionView、SessionFinishView
"""
from datetime import timedelta

import random

from django.db import transaction
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mq.services import enqueue

from .models import Book, DayRecord, VocabState, Word, WordProgress
from .serializers import serialize_book, serialize_today, serialize_word


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def get_state(user):
    state, _ = VocabState.objects.get_or_create(
        user=user, defaults={'book': Book.objects.order_by('order').first()},
    )
    return state


def serialize_state(user):
    state = get_state(user)
    today_record = DayRecord.objects.filter(user=user, date=timezone.localdate()).first()
    today = serialize_today(today_record)
    notebook = list(
        WordProgress.objects.filter(user=user, status='learning')
        .values_list('word_id', flat=True)
    )
    due_review = 0
    if state.book_id:
        due_review = WordProgress.objects.filter(
            user=user, word__book=state.book,
            status__in=('learning', 'known'),
            next_review__lte=timezone.now(),
        ).count()
    return {
        'bookId': state.book_id,
        'dailyGoal': state.daily_goal,
        'xp': state.xp,
        'today': today,
        'plan': {
            'newRemaining': max(0, state.daily_goal - today['learned']),
            'dueReview': due_review,
        },
        'notebook': notebook,
    }


# ---- 词书浏览 ----


class BookListView(APIView):
    """词书列表：返回全部词书及当前用户已学进度。"""

    def get(self, request):
        books = Book.objects.prefetch_related('words').all()
        return Response([serialize_book(b, request.user) for b in books])


class BookWordsView(APIView):
    """词书词条：返回指定词书全部单词及当前用户掌握状态（参数：book_id）。"""

    def get(self, request, book_id):
        book = Book.objects.filter(pk=book_id).first()
        if book is None:
            return error('词书不存在', 404)
        status_map = dict(
            WordProgress.objects.filter(user=request.user, word__book=book)
            .values_list('word_id', 'status')
        )
        return Response([
            serialize_word(w, status_map.get(w.id, 'new')) for w in book.words.all()
        ])


# ---- 学习状态 ----


class StateView(APIView):
    """学习状态：GET 返回当前词书/每日目标/今日数据/生词本；PUT 修改 bookId 与 dailyGoal。"""

    def get(self, request):
        return Response(serialize_state(request.user))

    def put(self, request):
        state = get_state(request.user)
        book_id = request.data.get('bookId')
        daily_goal = request.data.get('dailyGoal')
        if book_id is not None:
            if not Book.objects.filter(pk=book_id).exists():
                return error('词书不存在', 404)
            state.book_id = book_id
        if daily_goal is not None:
            try:
                daily_goal = int(daily_goal)
            except (TypeError, ValueError):
                return error('dailyGoal 需为整数')
            if not (1 <= daily_goal <= 200):
                return error('dailyGoal 需在 1-200 之间')
            state.daily_goal = daily_goal
        state.save()
        return Response(serialize_state(request.user))


# ---- 学词会话 ----


class SessionView(APIView):
    """生成学词会话：mode=learn 先排到期复习再补新词，mode=review 仅到期复习词；附选择题选项。"""

    def get(self, request):
        mode = request.query_params.get('mode', 'learn')
        if mode not in ('learn', 'review'):
            return error('mode 需为 learn 或 review')
        state = get_state(request.user)
        book = state.book
        if book is None:
            return Response([])
        now = timezone.now()
        progress_map = {
            p.word_id: p
            for p in WordProgress.objects.filter(user=request.user, word__book=book)
        }
        picked = []
        if mode == 'learn':
            # 先复习之前学过且到期的词，再补足今天的新词
            review, fresh = [], []
            for word in book.words.all():
                p = progress_map.get(word.id)
                if p is None or p.status == 'new':
                    fresh.append(word)
                elif p.next_review is not None and p.next_review <= now:
                    review.append(word)
            review.sort(key=lambda w: progress_map[w.id].next_review)
            picked = review[:state.daily_goal] + fresh[:state.daily_goal]
        else:
            for word in book.words.all():
                p = progress_map.get(word.id)
                if (
                    p is not None
                    and p.status != 'new'
                    and p.next_review is not None
                    and p.next_review <= now
                ):
                    picked.append(word)

        pool = list(book.words.values_list('id', 'pos', 'meaning'))
        payload = []
        for word in picked:
            item = serialize_word(word)
            distractors = []
            for w_id, w_pos, w_meaning in random.sample(pool, min(len(pool), 60)):
                if w_id == word.id or not w_meaning or w_meaning == word.meaning:
                    continue
                if any(d['meaning'] == w_meaning for d in distractors):
                    continue
                distractors.append({'pos': w_pos, 'meaning': w_meaning})
                if len(distractors) >= 3:
                    break
            options = [{'pos': word.pos, 'meaning': word.meaning, 'correct': True}]
            options += [{'pos': d['pos'], 'meaning': d['meaning'], 'correct': False} for d in distractors]
            random.shuffle(options)
            item['options'] = options
            payload.append(item)
        return Response(payload)


class SessionFinishView(APIView):
    """提交会话结果：批量更新单词进度、当日记录与经验值（参数：mode、seconds、results）。"""

    def post(self, request):
        mode = request.data.get('mode', 'learn')
        if mode not in ('learn', 'review'):
            return error('mode 需为 learn 或 review')
        try:
            seconds = max(0, int(request.data.get('seconds') or 0))
        except (TypeError, ValueError):
            seconds = 0
        results = request.data.get('results') or []
        if not isinstance(results, list):
            return error('results 需为数组')

        now = timezone.now()
        user = request.user
        state = get_state(user)
        today = timezone.localdate()
        xp_gained = 0
        correct = 0
        words_out = []

        with transaction.atomic():
            record, _ = DayRecord.objects.get_or_create(user=user, date=today)
            for item in results:
                word_id = item.get('wordId')
                known = bool(item.get('known'))
                word = Word.objects.filter(pk=word_id).first()
                if word is None:
                    continue
                progress, _ = WordProgress.objects.get_or_create(user=user, word=word)
                was_new = progress.status == 'new' and not progress.correct_count and not progress.wrong_count
                if known:
                    progress.correct_count += 1
                    progress.status = 'known' if progress.correct_count >= 2 else 'learning'
                    progress.next_review = now + timedelta(days=1)
                    xp_gained += 10
                    correct += 1
                else:
                    progress.wrong_count += 1
                    progress.status = 'learning'
                    progress.next_review = now + timedelta(hours=4)
                    xp_gained += 2
                progress.last_seen = now
                progress.save()
                words_out.append({'wordId': word.id, 'status': progress.status})
                record.answered += 1
                if was_new:
                    record.learned += 1
                else:
                    record.reviewed += 1
                if known:
                    record.correct += 1
            record.seconds += seconds
            record.save()
            state.xp += xp_gained
            state.save(update_fields=['xp'])

        enqueue('vocab.session_done', {
            'userId': user.pk,
            'mode': mode,
            'total': len(words_out),
            'correct': correct,
        })
        today_record = DayRecord.objects.get(user=user, date=today)
        return Response({
            'xpGained': xp_gained,
            'xp': state.xp,
            'today': serialize_today(today_record),
            'words': words_out,
        })
