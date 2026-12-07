"""学习看板路由。

职责：首页看板汇总、全局搜索、今日计划新增与完成切换。
关键接口/模型：''（看板）、search、plan、plan/<pk>/toggle
"""
from django.urls import path

from .views import DashboardView, PlanListView, PlanToggleView, SearchView

urlpatterns = [
    # 首页看板汇总（连续天数/今日数据/计划/周报/统计）
    path('', DashboardView.as_view()),
    # 全局搜索（课程 + 单词）
    path('search', SearchView.as_view()),
    # 新增计划任务
    path('plan', PlanListView.as_view()),
    # 切换任务完成状态
    path('plan/<int:pk>/toggle', PlanToggleView.as_view()),
]
