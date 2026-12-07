"""课程模块序列化工具。

职责：组合 Course/Unit/Lesson/Enrollment 数据，输出课程列表项与课程详情结构。
关键接口/模型：serialize_course_list_item(course, user)、serialize_course_detail(course, user)、serialize_message(msg)
"""
from django.utils import timezone

from .models import Enrollment


def get_enrollment(user, course):
    if not user.is_authenticated:
        return None
    return Enrollment.objects.filter(user=user, course=course).first()


def serialize_message(msg):
    """序列化讨论区留言（昵称、内容、格式化时间）。"""
    local = timezone.localtime(msg.created_at)
    return {'name': msg.name, 'text': msg.text, 'time': local.strftime('%m-%d %H:%M')}


def serialize_course_list_item(course, user):
    """序列化课程列表项：含当前用户学习进度与状态。"""
    enrollment = get_enrollment(user, course)
    progress = enrollment.progress() if enrollment else 0
    return {
        'slug': course.slug,
        'title': course.title,
        'badge': course.badge,
        'cover': course.cover,
        'level': course.badge,  # 级别标签，前端单独突出展示
        'lessons': course.lessons_total,
        'weeks': course.weeks,
        'hours': course.hours,
        'desc': course.desc,
        'progress': progress,
        'status': 'learning' if progress > 0 else 'new',
    }


def serialize_course_detail(course, user):
    """序列化课程详情：单元课时树、完成状态、教师信息与最近 20 条讨论。"""
    enrollment = get_enrollment(user, course)
    completed = set(enrollment.completed_lessons) if enrollment else set()
    units = []
    for unit in course.units.prefetch_related('lessons'):
        lessons = [
            {
                'id': lesson.lesson_id,
                'title': lesson.title,
                'len': lesson.len,
                'summary': lesson.summary,
                'audio': lesson.audio,
                'completed': lesson.lesson_id in completed,
            }
            for lesson in unit.lessons.all()
        ]
        units.append({'title': unit.title, 'lessons': lessons})
    # 讨论区只展示最近 20 条，返回时按时间正序（旧→新）排列
    recent_messages = course.messages.select_related('user').order_by('-created_at', '-id')[:20]
    messages = [serialize_message(m) for m in reversed(list(recent_messages))]
    return {
        'slug': course.slug,
        'title': course.title,
        'badge': course.badge,
        'cover': course.cover,
        'tags': course.tags,
        'rating': course.rating,
        'desc': course.desc,
        'facts': {
            'lessons': course.lessons_total,
            'units': course.units_total,
            'hours': course.hours,
            'learners': course.learners,
        },
        'teacher': {'name': course.teacher_name, 'title': course.teacher_title},
        'units': units,
        'progress': enrollment.progress() if enrollment else 0,
        'followed': enrollment.followed if enrollment else False,
        'discussion': messages,
    }
