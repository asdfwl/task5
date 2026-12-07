"""消息队列路由。

职责：查询 MQ 任务列表（调试用）。
关键接口/模型：tasks
"""
from django.urls import path

from .views import TaskListView

urlpatterns = [
    # MQ 任务列表
    path('tasks', TaskListView.as_view()),
]
