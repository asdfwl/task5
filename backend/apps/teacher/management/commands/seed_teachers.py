"""演示教师账号种子命令。

职责：创建演示教师账号并把对应课程归属到教师名下（幂等）。
关键接口/模型：Command（python manage.py seed_teachers）
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from apps.accounts.models import Profile
from apps.courses.models import Course

PASSWORD = 'teach1234'

TEACHERS = [
    {'username': 'zhouyining', 'name': '周以宁', 'course': 'ielts-listening', 'title': '前雅思听力 8.5 分 · 8 年教龄'},
    {'username': 'linyizhou', 'name': '林一舟', 'course': 'biz-speaking', 'title': '前外企培训总监 · 10 年商务口语教学'},
    {'username': 'chenzhiyao', 'name': '陈知遥', 'course': 'cet4-sprint', 'title': '四级教研组长 · 带出 3000+ 过级学员'},
]


class Command(BaseCommand):
    help = '创建演示教师账号并将课程归属到教师账号（幂等）'

    def handle(self, *args, **options):
        for item in TEACHERS:
            user, created = User.objects.get_or_create(
                username=item['username'],
                defaults={'email': f"{item['username']}@linguabridge.local"},
            )
            if created:
                user.set_password(PASSWORD)
                user.save(update_fields=['password'])
            profile, _ = Profile.objects.get_or_create(
                user=user, defaults={'name': item['name'], 'role': 'teacher'}
            )
            profile.name = item['name']
            profile.role = 'teacher'
            profile.save()

            course = Course.objects.filter(slug=item['course']).first()
            if course:
                course.teacher = user
                course.teacher_name = item['name']
                course.teacher_title = item['title']
                course.save(update_fields=['teacher', 'teacher_name', 'teacher_title'])

        self.stdout.write(self.style.SUCCESS(
            f'教师种子完成: {Profile.objects.filter(role="teacher").count()} 位教师 / '
            f'{Course.objects.filter(teacher__isnull=False).count()} 门课程已归属'
        ))
