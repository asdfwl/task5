"""社区数据模型。

职责：定义学习小组、成员关系、帖子与点赞。
关键接口/模型：Group、Membership、Post、PostLike
"""
from django.contrib.auth.models import User
from django.db import models


class Group(models.Model):
    """学习小组：社区中的一个讨论版块。"""

    id = models.CharField(max_length=32, primary_key=True)
    name = models.CharField(max_length=32)
    en = models.CharField(max_length=64)  # 英文名
    desc = models.TextField(default='')
    tone = models.CharField(max_length=16, default='teal')  # 主题色
    members_base = models.IntegerField(default=0)  # 展示用基础成员数（种子数据）

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.id


class Membership(models.Model):
    """小组成员关系：用户与小组的多对多关联（唯一约束）。"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='community_memberships')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='memberships')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'group'], name='unique_membership'),
        ]

    def __str__(self):
        return f'{self.user.username}@{self.group_id}'


class Post(models.Model):
    """小组帖子：一条用户留言（作者删除时保留帖子，user 置空）。"""

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='posts')
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='community_posts',
    )
    author_name = models.CharField(max_length=32)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    likes_base = models.IntegerField(default=0)  # 展示用基础点赞数（种子数据）

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'{self.author_name}: {self.text[:20]}'


class PostLike(models.Model):
    """帖子点赞：用户对帖子的唯一点赞记录。"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='community_post_likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='unique_post_like'),
        ]

    def __str__(self):
        return f'{self.user.username}likes#{self.post_id}'
