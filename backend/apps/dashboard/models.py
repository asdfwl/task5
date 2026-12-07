"""学习看板数据模型。

职责：定义用户每日学习计划任务 PlanTask。
关键接口/模型：PlanTask
"""
from django.contrib.auth.models import User
from django.db import models


class PlanTask(models.Model):
    """学习计划任务：用户在「今日计划」中的一条待办。"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='plan_tasks')
    title = models.CharField(max_length=128)
    meta = models.CharField(max_length=128, blank=True, default='')
    done = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.user.username}: {self.title}'
