"""账号与鉴权数据模型。

职责：定义用户资料 Profile（角色/等级/目标）与邮箱验证码 EmailCode。
关键接口/模型：Profile、EmailCode
"""
from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    """用户资料：与 User 一对一，记录昵称、角色、英语水平与学习目标。"""

    ROLE_CHOICES = [
        ('student', 'student'),
        ('teacher', 'teacher'),
        ('admin', 'admin'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField(max_length=16)
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default='student')  # 角色：student/teacher/admin
    level = models.CharField(max_length=8, default='B2')  # 英语水平（CEFR 等级）
    target = models.CharField(max_length=64, blank=True, default='')  # 学习目标

    def __str__(self):
        return f'{self.user.username}({self.name})'


class EmailCode(models.Model):
    """邮箱验证码。注册时校验，10 分钟内有效，一次性使用。"""

    email = models.EmailField()
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=16, default='register')
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.email} / {self.code}'
