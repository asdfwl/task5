"""课程路由。

职责：课程列表/详情、关注课程、课时完成打卡、课程讨论区。
关键接口/模型：''（列表）、<slug>（详情）、follow、lessons/<id>/complete、discussion
"""
from django.urls import path

from .views import (
    CourseDetailView,
    CourseListView,
    DiscussionView,
    FollowView,
    LessonCompleteView,
)

urlpatterns = [
    # 课程列表
    path('', CourseListView.as_view()),
    # 课程详情
    path('<slug:slug>', CourseDetailView.as_view()),
    # 关注 / 取消关注课程
    path('<slug:slug>/follow', FollowView.as_view()),
    # 标记课时完成
    path('<slug:slug>/lessons/<str:lesson_id>/complete', LessonCompleteView.as_view()),
    # 课程讨论区发布留言
    path('<slug:slug>/discussion', DiscussionView.as_view()),
]
