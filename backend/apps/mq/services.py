"""MQ 生产者服务。

职责：向数据库任务表投递异步任务（供各业务模块调用）。
关键接口/模型：enqueue(topic, payload, delay_seconds=0)
"""
from datetime import timedelta

from django.utils import timezone

from .models import MQTask


def enqueue(topic, payload, delay_seconds=0):
    """投递一个异步任务；delay_seconds 指定延迟执行秒数。"""
    return MQTask.objects.create(
        topic=topic,
        payload=payload,
        run_after=timezone.now() + timedelta(seconds=delay_seconds),
    )
