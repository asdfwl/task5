"""考试路由。

职责：考试科目/试卷浏览、试卷作答、提交判分、答案解析与作答记录查询。
关键接口/模型：subjects、papers、papers/<id>/submit、papers/<id>/answers、records
"""
from django.urls import path

from .views import (
    ExamPaperAnswerView,
    ExamPaperDetailView,
    ExamPaperListView,
    ExamRecordListView,
    ExamSubjectDetailView,
    ExamSubjectListView,
    ExamSubmitView,
)

urlpatterns = [
    # 科目列表（含我的最佳分）
    path('subjects', ExamSubjectListView.as_view()),
    # 科目详情（含该科目下全部试卷）
    path('subjects/<str:subject_id>', ExamSubjectDetailView.as_view()),
    # 试卷列表
    path('papers', ExamPaperListView.as_view()),
    # 试卷详情（题目，不含答案）
    path('papers/<str:paper_id>', ExamPaperDetailView.as_view()),
    # 答案解析（直接下发答案与解析）
    path('papers/<str:paper_id>/answers', ExamPaperAnswerView.as_view()),
    # 提交作答并判分
    path('papers/<str:paper_id>/submit', ExamSubmitView.as_view()),
    # 我的作答记录
    path('records', ExamRecordListView.as_view()),
]
