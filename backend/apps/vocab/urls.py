"""词汇路由。

职责：词书列表与词条、学习状态（当前词书/每日目标/生词本）、学词会话与提交结果。
关键接口/模型：books、books/<id>/words、state、session、session/finish
"""
from django.urls import path

from .views import BookListView, BookWordsView, SessionFinishView, SessionView, StateView

urlpatterns = [
    # 词书列表（含已学进度）
    path('books', BookListView.as_view()),
    # 词书词条（含掌握状态）
    path('books/<str:book_id>/words', BookWordsView.as_view()),
    # 词汇学习状态（GET 查询 / PUT 修改当前词书与每日目标）
    path('state', StateView.as_view()),
    # 生成一次学词/复习会话（含选择题选项）
    path('session', SessionView.as_view()),
    # 提交会话结果（更新进度、当日记录与经验值）
    path('session/finish', SessionFinishView.as_view()),
]
