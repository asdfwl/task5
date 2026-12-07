"""消息队列数据模型。

职责：定义基于数据库的异步任务表 MQTask（topic + payload + 状态机）。
关键接口/模型：MQTask
"""
from django.db import models


class MQTask(models.Model):
    """异步任务：由 mqworker 消费，pending→running→done/failed，失败可重试。"""

    STATUS_CHOICES = [
        ('pending', 'pending'),
        ('running', 'running'),
        ('done', 'done'),
        ('failed', 'failed'),
    ]

    topic = models.CharField(max_length=64)  # 任务类型，对应 registry 中的 handler
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    run_after = models.DateTimeField()  # 到点才可被消费（支持延迟任务）
    retries = models.IntegerField(default=0)  # 已重试次数
    result = models.TextField(blank=True, default='')  # 执行结果或错误信息
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'mq_task'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.topic}#{self.pk}({self.status})'
