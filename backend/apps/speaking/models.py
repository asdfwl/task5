"""口语练习数据模型。

职责：定义跟读句子（Sentence）与用户跟读记录（Attempt）。
关键接口/模型：Sentence、Attempt
"""
from django.contrib.auth.models import User
from django.db import models


class Sentence(models.Model):
    """跟读句子：一条口语练习素材，含译文、训练重点与技巧提示。"""

    id = models.CharField(max_length=32, primary_key=True)
    text = models.TextField()
    cn = models.TextField(default='')  # 中文译文
    focus = models.CharField(max_length=32, default='')  # 训练重点（如连读/语调）
    tip = models.TextField(default='')
    level = models.CharField(max_length=8, default='B1')
    duration = models.IntegerField(default=10)  # 建议朗读时长（秒）
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.id


class Attempt(models.Model):
    """跟读记录：一次口语练习的评分、识别文本与反馈（source=asr 自动评分 / self 自评）。"""

    SOURCE_CHOICES = [
        ('asr', 'asr'),
        ('self', 'self'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='speaking_attempts')
    sentence = models.ForeignKey(Sentence, on_delete=models.CASCADE, related_name='attempts')
    score = models.IntegerField(default=0)
    transcript = models.TextField(default='', blank=True)
    seconds = models.FloatField(default=0)
    source = models.CharField(max_length=8, choices=SOURCE_CHOICES, default='asr')
    feedback = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'{self.user.username}:{self.sentence_id}({self.score})'
