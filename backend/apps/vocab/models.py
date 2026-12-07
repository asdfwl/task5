"""词汇数据模型。

职责：定义词书（Book）、词条（Word）、用户单词学习进度（WordProgress）、
词汇学习状态（VocabState）与每日学习记录（DayRecord）。
关键接口/模型：Book、Word、WordProgress、VocabState、DayRecord
"""
from django.contrib.auth.models import User
from django.db import models


class Book(models.Model):
    """词书：一组按场景组织的单词集合。"""

    id = models.CharField(max_length=32, primary_key=True)
    name = models.CharField(max_length=32)
    en = models.CharField(max_length=64)  # 英文名
    tag = models.CharField(max_length=64)
    tone = models.CharField(max_length=16, default='teal')  # 主题色
    desc = models.TextField(default='')
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.id


class Word(models.Model):
    """词条：词书中的一个单词，含音标、词性、释义、例句、助记与搭配。"""

    id = models.CharField(max_length=64, primary_key=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='words')
    word = models.CharField(max_length=64)
    ipa = models.CharField(max_length=64, default='')  # 音标
    pos = models.CharField(max_length=32, default='')  # 词性
    meaning = models.CharField(max_length=128, default='')
    en = models.CharField(max_length=128, default='')  # 英文释义
    example = models.TextField(default='')
    cn = models.TextField(default='')  # 例句中文
    mnemonic = models.TextField(default='')  # 助记
    colloc = models.JSONField(default=list)  # 常见搭配
    scene = models.CharField(max_length=32, default='')
    tone = models.CharField(max_length=16, default='teal')

    def __str__(self):
        return self.word


class WordProgress(models.Model):
    """单词学习进度：用户对某词的掌握状态（new/learning/known）与复习计划。"""

    STATUS_CHOICES = [
        ('new', 'new'),
        ('learning', 'learning'),
        ('known', 'known'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='word_progress')
    word = models.ForeignKey(Word, on_delete=models.CASCADE)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='new')
    correct_count = models.IntegerField(default=0)
    wrong_count = models.IntegerField(default=0)
    last_seen = models.DateTimeField(null=True, blank=True)
    next_review = models.DateTimeField(null=True, blank=True)  # 下次复习时间

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'word'], name='unique_word_progress'),
        ]

    def __str__(self):
        return f'{self.user.username}:{self.word_id}({self.status})'


class VocabState(models.Model):
    """词汇学习状态：当前选择的词书、每日目标与经验值（与用户一对一）。"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vocab_state')
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True)  # 当前词书
    daily_goal = models.IntegerField(default=12)  # 每日目标词数
    xp = models.IntegerField(default=0)  # 经验值

    def __str__(self):
        return f'{self.user.username} state'


class DayRecord(models.Model):
    """每日学习记录：按天累计答题、新学/复习词数与学习时长（秒）。"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='day_records')
    date = models.DateField()
    answered = models.IntegerField(default=0)
    correct = models.IntegerField(default=0)
    learned = models.IntegerField(default=0)
    reviewed = models.IntegerField(default=0)
    seconds = models.IntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'date'], name='unique_day_record'),
        ]

    def __str__(self):
        return f'{self.user.username}@{self.date}'
