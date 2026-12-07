"""口语练习视图。

职责：跟读句子列表、练习状态统计、提交跟读记录（ASR 文本相似度 + 语速评分，
或用户自评分），完成后投递 MQ。
关键接口/模型：SentenceListView、SpeakingStateView、AttemptCreateView
"""
import difflib
import re

from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mq.services import enqueue

from .models import Attempt, Sentence
from .serializers import serialize_attempt, serialize_sentence


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def words_of(text):
    return re.findall(r"[a-z']+", text.lower())


def pace_score(word_count, seconds):
    """语速系数：1.2-3.0 词/秒得满分，两侧线性衰减到 0。"""
    if seconds <= 0:
        return 0.6
    rate = word_count / seconds
    if 1.2 <= rate <= 3.0:
        return 1.0
    if rate < 1.2:
        return max(0.0, rate / 1.2)
    return max(0.0, 1 - (rate - 3.0) / 3.0)


def build_feedback(similarity, word_count, seconds):
    feedback = []
    if similarity >= 0.9:
        feedback.append({'type': 'ok', 'text': '几乎每个词都听清了，继续保持这个节奏。'})
    elif similarity < 0.7:
        feedback.append({'type': 'warn', 'text': '有较多词未识别，建议放慢语速逐句跟读。'})
    else:
        feedback.append({'type': 'ok', 'text': '大部分词已识别，可以再注意连读与重音。'})
    if seconds <= 0:
        feedback.append({'type': 'warn', 'text': '没有记录录音时长，语速得分按默认值计算。'})
    else:
        rate = word_count / seconds
        if rate > 3.0:
            feedback.append({
                'type': 'warn',
                'text': f'语速偏快（约 {rate:.1f} 词/秒），先放慢到 3 词/秒以内。',
            })
        elif rate < 1.2:
            feedback.append({
                'type': 'warn',
                'text': f'语速偏慢（约 {rate:.1f} 词/秒），尝试按意群连贯起来。',
            })
        else:
            feedback.append({
                'type': 'ok',
                'text': f'语速自然（约 {rate:.1f} 词/秒），节奏控制得不错。',
            })
    return feedback


def self_feedback(score):
    feedback = []
    if score >= 60:
        feedback.append({'type': 'ok', 'text': f'已记录自评分 {score} 分，继续保持练习频率。'})
    else:
        feedback.append({'type': 'warn', 'text': f'自评分 {score} 分偏低，建议再跟读一遍并录音对比。'})
    if score >= 85:
        feedback.append({'type': 'ok', 'text': '状态不错，可以挑战更长的句子与更自然的连读。'})
    else:
        feedback.append({'type': 'warn', 'text': '下次录音后与原句逐句比对，重点看重音与停顿。'})
    return feedback


def serialize_state(user):
    attempts = Attempt.objects.filter(user=user)
    scores = list(attempts.values_list('score', flat=True))
    today_scores = list(
        attempts.filter(created_at__date=timezone.localdate()).values_list('score', flat=True)
    )
    recent = list(attempts.select_related('sentence')[:5])
    return {
        'totalAttempts': len(scores),
        'avgScore': round(sum(scores) / len(scores)) if scores else 0,
        'bestScore': max(scores) if scores else 0,
        'today': {
            'attempts': len(today_scores),
            'avgScore': round(sum(today_scores) / len(today_scores)) if today_scores else 0,
        },
        'recent': [serialize_attempt(a) for a in recent],
    }


# ---- 跟读句子与状态 ----


class SentenceListView(APIView):
    """跟读句子列表：返回全部练习素材。"""

    def get(self, request):
        return Response([serialize_sentence(s) for s in Sentence.objects.all()])


class SpeakingStateView(APIView):
    """口语状态：累计次数、均分、最佳分、今日数据与最近 5 条记录。"""

    def get(self, request):
        return Response(serialize_state(request.user))


# ---- 提交跟读 ----


class AttemptCreateView(APIView):
    """提交跟读：传 transcript 走 ASR 评分（相似度 80% + 语速 20%），否则传 selfScore 自评。"""

    def post(self, request):
        sentence_id = request.data.get('sentenceId')
        if not sentence_id:
            return error('缺少句子 ID')
        sentence = Sentence.objects.filter(pk=sentence_id).first()
        if sentence is None:
            return error('句子不存在', 404)
        try:
            seconds = max(0.0, float(request.data.get('seconds') or 0))
        except (TypeError, ValueError):
            seconds = 0.0

        transcript = (request.data.get('transcript') or '').strip()
        if transcript:
            target_words = words_of(sentence.text)
            heard_words = words_of(transcript)
            similarity = difflib.SequenceMatcher(None, target_words, heard_words).ratio()
            pace = pace_score(len(heard_words), seconds)
            score = max(0, min(100, round(similarity * 80 + pace * 20)))
            source = 'asr'
            feedback = build_feedback(similarity, len(heard_words), seconds)
        else:
            raw = request.data.get('selfScore')
            if raw is None:
                return error('缺少识别文本或自评分')
            try:
                score = int(raw)
            except (TypeError, ValueError):
                return error('自评分需为 0-100 的整数')
            if not (0 <= score <= 100):
                return error('自评分需在 0-100 之间')
            source = 'self'
            feedback = self_feedback(score)

        attempt = Attempt.objects.create(
            user=request.user,
            sentence=sentence,
            score=score,
            transcript=transcript,
            seconds=seconds,
            source=source,
            feedback=feedback,
        )
        enqueue('speaking.attempt_done', {
            'userId': request.user.pk,
            'sentenceId': sentence_id,
            'score': score,
        })
        return Response({
            'attempt': serialize_attempt(attempt),
            'stats': serialize_state(request.user),
        })
