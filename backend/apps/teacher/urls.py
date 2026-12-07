"""教师端路由。

职责：教师工作台总览、我授课程详情与课程留言回复。
关键接口/模型：overview、courses/<slug>、courses/<slug>/messages
"""
from django.urls import path

from .views import TeacherCourseView, TeacherMessageView, TeacherOverviewView

urlpatterns = [
    # 教师工作台总览（所授课程与学员数据）
    path('overview', TeacherOverviewView.as_view()),
    # 我授课程详情
    path('courses/<slug:slug>', TeacherCourseView.as_view()),
    # 课程讨论区教师回复
    path('courses/<slug:slug>/messages', TeacherMessageView.as_view()),
]
