"""考试模块序列化工具。

职责：把 Subject / Paper / Question / ExamRecord 转换为前端展示结构；
作答视图只下发题干与选项，不下发答案与解析。
关键接口/模型：serialize_subject、serialize_paper、serialize_question、serialize_answer、serialize_record
"""
from django.utils import timezone


def serialize_paper(paper, records=None):
    """序列化试卷元信息；传入作答记录时附带最佳分与次数。"""
    data = {
        'id': paper.id,
        'subjectId': paper.subject_id,
        'title': paper.title,
        'level': paper.level,
        'exam': paper.exam,
        'year': paper.year,
        'month': paper.month,
        'setNo': paper.set_no,
        'section': paper.section,
        'tag': paper.tag,
        'minutes': paper.minutes,
        'desc': paper.desc,
        'total': paper.questions.count(),
    }
    if records is not None:
        scores = [r.score for r in records if r.paper_id == paper.id]
        data['bestScore'] = max(scores) if scores else None
        data['attempts'] = len(scores)
    return data


def serialize_question(question):
    """序列化作答视图题目（不含答案与解析）。"""
    return {
        'id': question.id,
        'order': question.order,
        'section': question.section,
        'passage': question.passage,
        'stem': question.stem,
        'options': question.options,
    }


def serialize_answer(question):
    """序列化答案与解析（仅「答案解析」入口使用）。"""
    return {
        'id': question.id,
        'order': question.order,
        'section': question.section,
        'stem': question.stem,
        'answer': question.answer,
        'explanation': question.explanation,
    }


def serialize_subject(subject, records=None):
    """序列化科目卡片：含试卷/题目总数、最佳分与作答次数。"""
    papers = list(subject.papers.all())
    data = {
        'id': subject.id,
        'name': subject.name,
        'category': subject.category,
        'desc': subject.desc,
        'badge': subject.badge,
        'examDate': subject.exam_date.isoformat() if subject.exam_date else None,
        'paperCount': len(papers),
        'questionCount': sum(p.questions.count() for p in papers),
        'bestScore': None,
        'attempts': 0,
    }
    if records is not None:
        ids = {p.id for p in papers}
        scores = [r.score for r in records if r.paper_id in ids]
        data['bestScore'] = max(scores) if scores else None
        data['attempts'] = len(scores)
    return data


def serialize_record(record):
    """序列化一次作答记录（含试卷标题、得分与时间）。"""
    return {
        'id': record.pk,
        'paperId': record.paper_id,
        'title': record.paper.title,
        'subjectId': record.paper.subject_id,
        'section': record.paper.section,
        'correct': record.correct,
        'total': record.total,
        'score': record.score,
        'createdAt': timezone.localtime(record.created_at).isoformat(),
    }
