"""课程数据模型。

职责：定义课程（Course）、单元（Unit）、课时（Lesson）、选课记录（Enrollment）与课程讨论留言（DiscussionMessage）。
关键接口/模型：Course、Unit、Lesson、Enrollment、DiscussionMessage
"""
from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    """课程：一门完整的英语学习课程，含元信息与主讲教师。"""

    slug = models.SlugField(max_length=64, unique=True)  # 课程唯一标识（URL 用）
    title = models.CharField(max_length=128)
    badge = models.CharField(max_length=32)  # 级别标签（如 B2 / 雅思）
    cover = models.CharField(max_length=8)  # 封面主题色
    tags = models.JSONField(default=list)
    rating = models.FloatField(default=5.0)
    desc = models.TextField(default='')
    lessons_total = models.IntegerField(default=0)
    units_total = models.IntegerField(default=0)
    hours = models.IntegerField(default=0)
    learners = models.IntegerField(default=0)  # 展示用学习人数（种子数据）
    teacher_name = models.CharField(max_length=32)
    teacher_title = models.CharField(max_length=64, default='')
    teacher = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='teaching_courses'
    )
    weeks = models.CharField(max_length=16, default='')  # 建议学习周期

    def __str__(self):
        return self.slug


class Unit(models.Model):
    """单元：课程下的章节分组，按 order 排序。"""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='units')
    title = models.CharField(max_length=128)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.course.slug} - {self.title}'


class Lesson(models.Model):
    """课时：单元下的最小学习单元，lesson_id 在课程内唯一。"""

    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='lessons')
    lesson_id = models.CharField(max_length=16)
    title = models.CharField(max_length=128)
    len = models.CharField(max_length=16, default='')
    summary = models.TextField(default='')
    audio = models.TextField(default='')
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.unit.course.slug}/{self.lesson_id}'


class Enrollment(models.Model):
    """选课记录：用户对课程的报名、关注状态与已完成课时列表。"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    followed = models.BooleanField(default=False)  # 是否关注课程
    completed_lessons = models.JSONField(default=list)  # 已完成课时 lesson_id 列表

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'course'], name='unique_enrollment'),
        ]

    def progress(self):
        if self.course.lessons_total <= 0:
            return 0
        return round(len(self.completed_lessons) / self.course.lessons_total * 100)

    def __str__(self):
        return f'{self.user.username}@{self.course.slug}'


class DiscussionMessage(models.Model):
    """课程讨论区留言。"""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=32)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.name}: {self.text[:20]}'
