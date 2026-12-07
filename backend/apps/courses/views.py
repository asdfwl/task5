"""课程视图。

职责：课程列表与详情、关注切换、课时完成打卡（完成后投递 MQ）、课程讨论区留言。
关键接口/模型：CourseListView、CourseDetailView、FollowView、LessonCompleteView、DiscussionView
"""
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mq.services import enqueue

from .models import Course, DiscussionMessage, Enrollment, Lesson
from .serializers import (
    serialize_course_detail,
    serialize_course_list_item,
    serialize_message,
)


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


# ---- 课程浏览 ----


class CourseListView(APIView):
    """课程列表：返回全部课程及当前用户进度。"""

    def get(self, request):
        courses = Course.objects.all().order_by('id')
        return Response([serialize_course_list_item(c, request.user) for c in courses])


class CourseDetailView(APIView):
    """课程详情：按 slug 返回课程完整信息（单元课时树、讨论区等）。"""

    def get(self, request, slug):
        course = Course.objects.filter(slug=slug).first()
        if course is None:
            return error('课程不存在', 404)
        return Response(serialize_course_detail(course, request.user))


# ---- 学习互动 ----


class FollowView(APIView):
    """关注 / 取消关注课程（切换）。"""

    def post(self, request, slug):
        course = Course.objects.filter(slug=slug).first()
        if course is None:
            return error('课程不存在', 404)
        enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
        enrollment.followed = not enrollment.followed
        enrollment.save(update_fields=['followed'])
        return Response({'followed': enrollment.followed})


class LessonCompleteView(APIView):
    """标记课时完成：幂等，返回最新进度与已完成数（参数：slug、lesson_id）。"""

    def post(self, request, slug, lesson_id):
        course = Course.objects.filter(slug=slug).first()
        if course is None:
            return error('课程不存在', 404)
        if not Lesson.objects.filter(unit__course=course, lesson_id=lesson_id).exists():
            return error('课时不存在', 404)
        enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
        completed = list(enrollment.completed_lessons)
        if lesson_id not in completed:
            completed.append(lesson_id)
            enrollment.completed_lessons = completed
            enrollment.save(update_fields=['completed_lessons'])
            enqueue('course.lesson_completed', {
                'userId': request.user.pk,
                'slug': slug,
                'lessonId': lesson_id,
            })
        return Response({
            'progress': enrollment.progress(),
            'completedCount': len(enrollment.completed_lessons),
        })


class DiscussionView(APIView):
    """发布课程讨论区留言（参数：text，≤500 字）。"""

    def post(self, request, slug):
        course = Course.objects.filter(slug=slug).first()
        if course is None:
            return error('课程不存在', 404)
        text = (request.data.get('text') or '').strip()
        if not text:
            return error('留言内容不能为空')
        if len(text) > 500:
            return error('留言内容不能超过 500 字')
        name = request.user.profile.name
        msg = DiscussionMessage.objects.create(
            course=course, user=request.user, name=name, text=text,
        )
        return Response(serialize_message(msg))
