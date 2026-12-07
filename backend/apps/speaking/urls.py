"""口语练习路由。

职责：跟读句子列表、口语练习状态统计、提交跟读记录。
关键接口/模型：sentences、state、attempts
"""
from django.urls import path

from .views import AttemptCreateView, SentenceListView, SpeakingStateView

urlpatterns = [
    # 跟读句子列表
    path('sentences', SentenceListView.as_view()),
    # 我的口语练习统计（次数/均分/最佳/今日/最近记录）
    path('state', SpeakingStateView.as_view()),
    # 提交一次跟读（ASR 识别或自评分）
    path('attempts', AttemptCreateView.as_view()),
]
