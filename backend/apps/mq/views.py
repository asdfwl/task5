"""消息队列视图。

职责：提供 MQ 任务列表查询接口（调试用，参数 limit，1-100）。
关键接口/模型：TaskListView
"""
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import MQTask


def serialize_task(task):
    return {
        'id': task.pk,
        'topic': task.topic,
        'status': task.status,
        'payload': task.payload,
        'result': task.result,
        'retries': task.retries,
        'createdAt': task.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'finishedAt': task.finished_at.strftime('%Y-%m-%d %H:%M:%S') if task.finished_at else None,
    }


class TaskListView(APIView):
    """任务列表：按创建时间倒序返回最近任务（参数：limit，默认 20）。"""

    def get(self, request):
        try:
            limit = int(request.query_params.get('limit', 20))
        except ValueError:
            limit = 20
        limit = max(1, min(limit, 100))
        tasks = MQTask.objects.order_by('-created_at')[:limit]
        return Response([serialize_task(t) for t in tasks])
