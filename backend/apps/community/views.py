"""社区视图。

职责：学习小组列表与加入切换、小组内帖子列表与发布（发帖后投递 MQ）、帖子点赞切换。
关键接口/模型：GroupListView、GroupJoinView、PostListCreateView、PostLikeView
"""
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mq.services import enqueue

from .models import Group, Membership, Post, PostLike
from .serializers import serialize_group, serialize_post


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def get_group(group_id):
    return Group.objects.filter(pk=group_id).first()


# ---- 小组 ----


class GroupListView(APIView):
    """小组列表：返回全部小组及当前用户的加入状态。"""

    def get(self, request):
        joined_ids = set(
            Membership.objects.filter(user=request.user).values_list('group_id', flat=True)
        )
        groups = Group.objects.all()
        return Response([serialize_group(g, g.id in joined_ids) for g in groups])


class GroupJoinView(APIView):
    """加入 / 退出小组：已加入则退出，未加入则加入（参数：group_id）。"""

    def post(self, request, group_id):
        group = get_group(group_id)
        if group is None:
            return error('小组不存在', 404)
        membership = Membership.objects.filter(user=request.user, group=group).first()
        if membership is None:
            Membership.objects.create(user=request.user, group=group)
            joined = True
        else:
            membership.delete()
            joined = False
        return Response({
            'joined': joined,
            'members': group.members_base + group.memberships.count(),
        })


# ---- 帖子 ----


class PostListCreateView(APIView):
    """小组帖子：GET 取最近帖子（参数 limit，1-100），POST 发布新帖（参数 text，≤500 字）。"""

    def get(self, request, group_id):
        group = get_group(group_id)
        if group is None:
            return error('小组不存在', 404)
        try:
            limit = int(request.query_params.get('limit') or 30)
        except (TypeError, ValueError):
            limit = 30
        limit = max(1, min(limit, 100))
        # 先取最近 limit 条，再反转成时间正序，避免帖子超过 limit 后看不到新内容
        posts = list(group.posts.order_by('-created_at', '-id')[:limit])[::-1]
        liked_ids = set(
            PostLike.objects.filter(user=request.user, post__group=group)
            .values_list('post_id', flat=True)
        )
        return Response([
            serialize_post(p, p.pk in liked_ids, p.user_id == request.user.pk) for p in posts
        ])

    def post(self, request, group_id):
        group = get_group(group_id)
        if group is None:
            return error('小组不存在', 404)
        text = (request.data.get('text') or '').strip()
        if not text:
            return error('留言内容不能为空')
        if len(text) > 500:
            return error('留言内容不能超过 500 字')
        post = Post.objects.create(
            group=group,
            user=request.user,
            author_name=request.user.profile.name,
            text=text,
        )
        enqueue('community.post_created', {
            'userId': request.user.pk,
            'groupId': group.id,
            'postId': post.pk,
        })
        return Response(serialize_post(post, False, True))


class PostLikeView(APIView):
    """帖子点赞 / 取消点赞（切换），返回最新点赞数。"""

    def post(self, request, pk):
        post = Post.objects.filter(pk=pk).first()
        if post is None:
            return error('留言不存在', 404)
        like = PostLike.objects.filter(user=request.user, post=post).first()
        if like is None:
            PostLike.objects.create(user=request.user, post=post)
            liked = True
        else:
            like.delete()
            liked = False
        return Response({
            'likes': post.likes_base + post.likes.count(),
            'liked': liked,
        })
