"""词汇模块序列化工具。

职责：序列化词条、词书（含学习进度统计）与当日学习记录。
关键接口/模型：serialize_word、serialize_book、serialize_today
"""
from .models import WordProgress


def serialize_word(word, status=None):
    """序列化词条；status 传入时附带用户掌握状态。"""
    data = {
        'id': word.id,
        'word': word.word,
        'ipa': word.ipa,
        'pos': word.pos,
        'meaning': word.meaning,
        'en': word.en,
        'example': word.example,
        'cn': word.cn,
        'mnemonic': word.mnemonic,
        'colloc': word.colloc,
        'scene': word.scene,
        'tone': word.tone,
    }
    if status is not None:
        data['status'] = status
    return data


def serialize_book(book, user):
    """序列化词书：含总词数与该用户已学词数。"""
    total = book.words.count()
    learned = WordProgress.objects.filter(
        user=user, word__book=book,
    ).exclude(status='new').count()
    return {
        'id': book.id,
        'name': book.name,
        'en': book.en,
        'tag': book.tag,
        'tone': book.tone,
        'desc': book.desc,
        'total': total,
        'learned': learned,
    }


def serialize_today(record):
    """序列化当日学习记录；record 为 None 时返回全零。"""
    return {
        'answered': record.answered if record else 0,
        'correct': record.correct if record else 0,
        'learned': record.learned if record else 0,
        'reviewed': record.reviewed if record else 0,
        'seconds': record.seconds if record else 0,
    }
