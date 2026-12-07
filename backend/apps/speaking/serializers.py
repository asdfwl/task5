"""口语模块序列化工具。

职责：序列化跟读句子与跟读记录。
关键接口/模型：serialize_sentence(sentence)、serialize_attempt(attempt)
"""
from django.utils import timezone


def serialize_sentence(sentence):
    """序列化跟读句子（文本、译文、训练重点、难度与建议时长）。"""
    return {
        'id': sentence.id,
        'text': sentence.text,
        'cn': sentence.cn,
        'focus': sentence.focus,
        'tip': sentence.tip,
        'level': sentence.level,
        'duration': sentence.duration,
    }


def serialize_attempt(attempt):
    """序列化跟读记录（分数、识别文本、时长、来源、反馈与时间）。"""
    return {
        'id': attempt.pk,
        'sentenceId': attempt.sentence_id,
        'text': attempt.sentence.text,
        'score': attempt.score,
        'transcript': attempt.transcript,
        'seconds': attempt.seconds,
        'source': attempt.source,
        'feedback': attempt.feedback,
        'createdAt': timezone.localtime(attempt.created_at).isoformat(),
    }
