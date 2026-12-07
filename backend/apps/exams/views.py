"""考试视图。

职责：科目/试卷浏览、试卷作答（不下发答案）、提交判分并记录、答案解析、作答记录查询。
关键接口/模型：ExamSubjectListView、ExamSubjectDetailView、ExamPaperListView、
ExamPaperDetailView、ExamPaperAnswerView、ExamSubmitView、ExamRecordListView
"""
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ExamRecord, Paper, Subject
from .serializers import (
    serialize_answer,
    serialize_paper,
    serialize_question,
    serialize_record,
    serialize_subject,
)


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


# ---- 科目 / 试卷浏览 ----


class ExamSubjectListView(APIView):
    """科目列表：返回全部科目卡片及当前用户最佳分/作答次数。"""

    def get(self, request):
        records = list(ExamRecord.objects.filter(user=request.user))
        return Response([serialize_subject(s, records) for s in Subject.objects.all()])


class ExamSubjectDetailView(APIView):
    """科目详情：科目信息 + 该科目下全部试卷（含我的最佳分）。"""

    def get(self, request, subject_id):
        subject = Subject.objects.filter(pk=subject_id).first()
        if subject is None:
            return error('科目不存在', 404)
        records = list(ExamRecord.objects.filter(user=request.user))
        data = serialize_subject(subject, records)
        data['papers'] = [serialize_paper(p, records) for p in subject.papers.all()]
        return Response(data)


class ExamPaperListView(APIView):
    """试卷列表：返回全部试卷及当前用户最佳分/作答次数。"""

    def get(self, request):
        records = list(ExamRecord.objects.filter(user=request.user))
        return Response([serialize_paper(p, records) for p in Paper.objects.all()])


class ExamPaperDetailView(APIView):
    """返回试卷与题目，作答过程中不下发正确答案与解析。"""

    def get(self, request, paper_id):
        paper = Paper.objects.filter(pk=paper_id).first()
        if paper is None:
            return error('试卷不存在', 404)
        data = serialize_paper(paper)
        data['passage'] = paper.passage
        data['questions'] = [serialize_question(q) for q in paper.questions.all()]
        return Response(data)


class ExamPaperAnswerView(APIView):
    """答案解析：直接下发正确答案与解析，供「答案解析」入口使用。"""

    def get(self, request, paper_id):
        paper = Paper.objects.filter(pk=paper_id).first()
        if paper is None:
            return error('试卷不存在', 404)
        data = serialize_paper(paper)
        data['answers'] = [serialize_answer(q) for q in paper.questions.all()]
        return Response(data)


# ---- 作答与判分 ----


class ExamSubmitView(APIView):
    """提交作答：按题判分、生成 ExamRecord，并返回逐题对错与解析（参数：answers 字典）。"""

    def post(self, request, paper_id):
        paper = Paper.objects.filter(pk=paper_id).first()
        if paper is None:
            return error('试卷不存在', 404)

        raw = request.data.get('answers')
        if not isinstance(raw, dict):
            return error('答案格式不正确')

        questions = list(paper.questions.all())
        if not questions:
            return error('该试卷暂无题目', 400)

        detail = []
        correct = 0
        for q in questions:
            picked = (raw.get(q.id) or '').strip().upper()
            ok = picked == q.answer
            if ok:
                correct += 1
            detail.append({
                'id': q.id,
                'picked': picked,
                'answer': q.answer,
                'correct': ok,
                'explanation': q.explanation,
            })

        total = len(questions)
        score = round(correct / total * 100)

        record = ExamRecord.objects.create(
            user=request.user,
            paper=paper,
            correct=correct,
            total=total,
            score=score,
            answers=raw,
        )

        return Response({
            'record': serialize_record(record),
            'correct': correct,
            'total': total,
            'score': score,
            'detail': detail,
        })


# ---- 作答记录 ----


class ExamRecordListView(APIView):
    """作答记录：返回最近 20 条，支持按科目筛选（参数：subject）。"""

    def get(self, request):
        queryset = ExamRecord.objects.filter(user=request.user).select_related('paper')
        subject_id = request.query_params.get('subject')
        if subject_id:
            queryset = queryset.filter(paper__subject_id=subject_id)
        return Response([serialize_record(r) for r in queryset[:20]])
