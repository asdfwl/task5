"""教师端视图。

职责：教师工作台总览（所授课程、学员数、平均进度、新留言）、课程详情（学员列表+讨论区）、
教师回复课程留言。
关键接口/模型：TeacherOverviewView、TeacherCourseView、TeacherMessageView
"""
from datetime import timedelta

from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.courses.models import Course, DiscussionMessage, Enrollment
from apps.courses.serializers import serialize_message

from .permissions import IsTeacherRole


def error(detail, status=400):
    return Response({'detail': detail}, status=status)


def is_admin(user):
    return user.is_superuser or getattr(getattr(user, 'profile', None), 'role', '') == 'admin'


def teacher_courses(user):
    queryset = Course.objects.all() if is_admin(user) else Course.objects.filter(teacher=user)
    return queryset.annotate(
        student_count=Count('enrollments', distinct=True),
        message_count=Count('messages', distinct=True),
    ).order_by('-learners')


def progress_of(course):
    progresses = [e.progress() for e in course.enrollments.all()]
    return round(sum(progresses) / len(progresses)) if progresses else 0


def serialize_teacher_course(course):
    completed = sum(len(e.completed_lessons or []) for e in course.enrollments.all())
    avg = progress_of(course)
    return {
        'slug': course.slug,
        'title': course.title,
        'badge': course.badge,
        'cover': course.cover,
        'desc': course.desc,
        'lessons': course.lessons_total,
        'students': course.student_count,
        'enrollments': course.student_count,
        'avgProgress': avg,
        'lessonsCompleted': completed,
        'messages': course.message_count,
    }


# ---- 教师工作台 ----


class TeacherOverviewView(APIView):
    """工作台总览：所授课程汇总、学员数、平均进度、近 7 天新留言。"""

    permission_classes = [IsTeacherRole]

    def get(self, request):
        courses = teacher_courses(request.user)
        items = [serialize_teacher_course(c) for c in courses]
        enrollments = Enrollment.objects.filter(course__in=courses)
        student_ids = set(enrollments.values_list('user_id', flat=True))
        all_progress = [e.progress() for e in enrollments]
        week_ago = timezone.now() - timedelta(days=7)

        recent = (
            DiscussionMessage.objects.filter(course__in=courses)
            .select_related('course')
            .order_by('-created_at')[:6]
        )
        recent_messages = [
            {
                'course': msg.course.slug,
                'courseTitle': msg.course.title,
                'name': msg.name,
                'text': msg.text,
                'time': timezone.localtime(msg.created_at).strftime('%m-%d %H:%M'),
            }
            for msg in recent
        ]

        return Response({
            'summary': {
                'courses': len(items),
                'students': len(student_ids),
                'avgProgress': round(sum(all_progress) / len(all_progress)) if all_progress else 0,
                'lessonsCompleted': sum(item['lessonsCompleted'] for item in items),
                'newMessages': DiscussionMessage.objects.filter(
                    course__in=courses, created_at__gte=week_ago
                ).count(),
            },
            'courses': items,
            'recentMessages': recent_messages,
        })


class TeacherCourseView(APIView):
    """我授课程详情：课程信息、选课学员进度列表与讨论区留言（参数：slug）。"""

    permission_classes = [IsTeacherRole]

    def get(self, request, slug):
        course = get_object_or_404(teacher_courses(request.user), slug=slug)

        students = []
        for enrollment in course.enrollments.select_related('user__profile').order_by('-id'):
            profile = getattr(enrollment.user, 'profile', None)
            students.append({
                'id': enrollment.user_id,
                'name': profile.name if profile else enrollment.user.username,
                'account': enrollment.user.username,
                'level': profile.level if profile else '',
                'target': profile.target if profile else '',
                'progress': enrollment.progress(),
                'completedLessons': len(enrollment.completed_lessons or []),
                'lastLogin': timezone.localtime(enrollment.user.last_login).strftime('%m-%d %H:%M')
                if enrollment.user.last_login else '',
            })

        messages = [
            {
                **serialize_message(msg),
                'role': getattr(getattr(msg.user, 'profile', None), 'role', 'student'),
                'mine': msg.user_id == request.user.pk,
            }
            for msg in course.messages.select_related('user__profile')
        ]

        return Response({
            'course': serialize_teacher_course(course),
            'students': students,
            'messages': messages,
        })


class TeacherMessageView(APIView):
    """教师回复课程讨论区留言（参数：text，1-500 字）。"""

    permission_classes = [IsTeacherRole]

    def post(self, request, slug):
        course = get_object_or_404(teacher_courses(request.user), slug=slug)
        text = (request.data.get('text') or '').strip()
        if not (1 <= len(text) <= 500):
            return error('回复内容需为 1-500 个字符')
        profile = getattr(request.user, 'profile', None)
        msg = DiscussionMessage.objects.create(
            course=course,
            user=request.user,
            name=profile.name if profile else request.user.username,
            text=text,
        )
        return Response({
            **serialize_message(msg),
            'role': 'teacher',
            'mine': True,
        })
