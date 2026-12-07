"""社区路由。

职责：小组列表、加入/退出小组、小组内帖子列表与发布、帖子点赞。
关键接口/模型：groups、groups/<id>/join、groups/<id>/posts、posts/<pk>/like
"""
from django.urls import path

from .views import GroupJoinView, GroupListView, PostLikeView, PostListCreateView

urlpatterns = [
    # 小组列表（含是否已加入）
    path('groups', GroupListView.as_view()),
    # 加入 / 退出小组（切换）
    path('groups/<str:group_id>/join', GroupJoinView.as_view()),
    # 小组帖子：GET 列表 / POST 发布
    path('groups/<str:group_id>/posts', PostListCreateView.as_view()),
    # 点赞 / 取消点赞（切换）
    path('posts/<int:pk>/like', PostLikeView.as_view()),
]
