"""项目根路由配置。

职责：把各业务 app 的 URL 统一挂载到 /api/ 前缀下，并暴露 Django admin。
关键接口/模型：urlpatterns（admin、accounts、courses、vocab、dashboard、mq、speaking、community、report、adminpanel、teacher、exams）
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Django 自带后台管理站点
    path('admin/', admin.site.urls),
    # 账号与鉴权（注册/登录/验证码）
    path('api/auth/', include('apps.accounts.urls')),
    # 课程
    path('api/courses/', include('apps.courses.urls')),
    # 词汇
    path('api/vocab/', include('apps.vocab.urls')),
    # 学习看板
    path('api/dashboard/', include('apps.dashboard.urls')),
    # 消息队列（异步任务）
    path('api/mq/', include('apps.mq.urls')),
    # 口语练习
    path('api/speaking/', include('apps.speaking.urls')),
    # 社区
    path('api/community/', include('apps.community.urls')),
    # 学习报告
    path('api/report/', include('apps.report.urls')),
    # 管理端接口
    path('api/admin/', include('apps.adminpanel.urls')),
    # 教师端接口
    path('api/teacher/', include('apps.teacher.urls')),
    # 考试
    path('api/exams/', include('apps.exams.urls')),
]
