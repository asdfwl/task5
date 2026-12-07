"""学习报告视图。

职责：提供周/月学习报告查询与「生成下周计划」接口。
关键接口/模型：ReportView、NextPlanView
"""
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import build_report, generate_next_plan


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


class ReportView(APIView):
    """学习报告：返回汇总数据、趋势、热力图、能力维度与薄弱项（参数：period=week|month）。"""

    def get(self, request):
        period = request.query_params.get('period', 'week')
        if period not in ('week', 'month'):
            return error('period 需为 week 或 month')
        return Response(build_report(request.user, period))


class NextPlanView(APIView):
    """生成下周计划：按周报薄弱项自动创建计划任务，返回新建任务列表。"""

    def post(self, request):
        created, weak_points = generate_next_plan(request.user)
        return Response({'created': created, 'weakPoints': weak_points})
