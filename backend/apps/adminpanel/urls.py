"""管理端路由。

职责：后台总览、用户/课程/教师/帖子/词书管理，以及学习报告与 Word 导出。
关键接口/模型：overview、learning-report、users、courses、teachers、posts、books 系列接口
"""
from django.urls import path

from .views import (
    BookAdminListView,
    BookDetailView,
    BookImportView,
    BookWordsImportView,
    CourseListView,
    CourseTeacherView,
    LearningReportExportView,
    LearningReportView,
    OverviewView,
    PostDetailView,
    PostListView,
    TeacherListView,
    UserDetailView,
    UserListView,
    UserPasswordView,
)

urlpatterns = [
    # 后台总览统计（用户/学习/内容/MQ）
    path('overview', OverviewView.as_view()),
    # 学习报告（学员维度汇总表）
    path('learning-report', LearningReportView.as_view()),
    # 学习报告 Word（.docx）导出
    path('learning-report/export', LearningReportExportView.as_view()),
    # 用户列表（支持搜索与角色筛选）
    path('users', UserListView.as_view()),
    # 修改用户角色/启停状态
    path('users/<int:pk>', UserDetailView.as_view()),
    # 管理员重置用户密码
    path('users/<int:pk>/reset-password', UserPasswordView.as_view()),
    # 课程列表（含选课与平均进度）
    path('courses', CourseListView.as_view()),
    # 分配/清空课程主讲教师
    path('courses/<slug:slug>', CourseTeacherView.as_view()),
    # 教师列表
    path('teachers', TeacherListView.as_view()),
    # 社区帖子列表（管理）
    path('posts', PostListView.as_view()),
    # 删除社区帖子
    path('posts/<int:pk>', PostDetailView.as_view()),
    # 词书列表
    path('books', BookAdminListView.as_view()),
    # 导入新词书（含词条）
    path('books/import', BookImportView.as_view()),
    # 向已有词书追加词条
    path('books/<str:book_id>/words/import', BookWordsImportView.as_view()),
    # 删除词书
    path('books/<str:book_id>', BookDetailView.as_view()),
]
