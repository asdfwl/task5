"""社区模块序列化工具。

职责：把 Group / Post 模型转换为前端需要的字典结构。
关键接口/模型：serialize_group(group, joined)、serialize_post(post, liked, mine)
"""
from django.utils import timezone


def format_time(value):
    return timezone.localtime(value).strftime('%m-%d %H:%M')


def serialize_group(group, joined):
    """序列化小组：含成员数、帖子数、是否已加入及最新一条帖子摘要。"""
    latest = group.posts.order_by('-created_at', '-id').first()
    return {
        'id': group.id,
        'name': group.name,
        'en': group.en,
        'desc': group.desc,
        'tone': group.tone,
        'members': group.members_base + group.memberships.count(),
        'posts': group.posts.count(),
        'joined': joined,
        'latest': (
            {'name': latest.author_name, 'text': latest.text, 'time': format_time(latest.created_at)}
            if latest else None
        ),
    }


def serialize_post(post, liked, mine):
    """序列化帖子：含点赞数、当前用户是否已赞、是否本人发布。"""
    return {
        'id': post.pk,
        'name': post.author_name,
        'text': post.text,
        'time': format_time(post.created_at),
        'likes': post.likes_base + post.likes.count(),
        'liked': liked,
        'mine': mine,
    }
