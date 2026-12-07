"""学习报告路由。

职责：周/月学习报告与一键生成下周计划。
关键接口/模型：''（报告）、next-plan（生成计划）
"""
from django.urls import path

from .views import NextPlanView, ReportView

urlpatterns = [
    # 学习报告（参数：period=week|month）
    path('', ReportView.as_view()),
    # 根据薄弱项生成下周计划
    path('next-plan', NextPlanView.as_view()),
]
