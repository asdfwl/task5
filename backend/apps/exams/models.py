"""考试数据模型。

职责：定义考试科目、真题试卷、题目与用户作答记录。
关键接口/模型：Subject、Paper、Question、ExamRecord
"""
from django.contrib.auth.models import User
from django.db import models


class Subject(models.Model):
    """考试科目：卡片层，按分类（大学考试 / 出国考试）分组。"""

    id = models.CharField(max_length=32, primary_key=True)
    name = models.CharField(max_length=64)
    category = models.CharField(max_length=32, default='大学考试')
    desc = models.CharField(max_length=128, default='')
    badge = models.CharField(max_length=64, default='')
    exam_date = models.DateField(null=True, blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Paper(models.Model):
    """真题试卷：一篇材料 + 若干小题，按考试类型与年份归档。"""

    id = models.CharField(max_length=48, primary_key=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='papers', null=True)
    title = models.CharField(max_length=128)
    level = models.CharField(max_length=16, default='CET-4')
    exam = models.CharField(max_length=16, default='CET-4')
    year = models.IntegerField(default=2024)
    month = models.IntegerField(default=6)
    set_no = models.IntegerField(default=1)
    section = models.CharField(max_length=32, default='阅读理解')
    tag = models.CharField(max_length=32, default='')
    minutes = models.IntegerField(default=10)
    passage = models.TextField(default='', blank=True)
    desc = models.TextField(default='', blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class Question(models.Model):
    """题目：试卷下的单个小题（单选），含题干、选项、答案与解析。"""

    id = models.CharField(max_length=48, primary_key=True)
    paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name='questions')
    order = models.IntegerField(default=0)
    section = models.CharField(max_length=32, default='', blank=True)
    passage = models.TextField(default='', blank=True)  # 小题独立材料（如听力/阅读片段）
    stem = models.TextField()
    options = models.JSONField(default=list)
    answer = models.CharField(max_length=4, default='A')
    explanation = models.TextField(default='', blank=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.id


class ExamRecord(models.Model):
    """一次作答记录，用于统计最佳成绩与最近练习。"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exam_records')
    paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name='records')
    correct = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    score = models.IntegerField(default=0)
    answers = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'{self.user.username}:{self.paper_id}({self.score})'
