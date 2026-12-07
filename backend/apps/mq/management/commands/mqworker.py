"""MQ 消费者命令。

职责：轮询消费 MQTask 任务（加行锁抢占），执行成功标记 done，失败重试最多 3 次。
关键接口/模型：Command（python manage.py mqworker [--once] [--interval 秒]）
"""
import time
import traceback
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.mq.models import MQTask
from apps.mq.registry import HANDLERS


class Command(BaseCommand):
    help = '运行 SQLite 消息队列消费者'

    def add_arguments(self, parser):
        parser.add_argument('--once', action='store_true', help='只处理一轮后退出')
        parser.add_argument('--interval', type=float, default=1.0, help='轮询间隔秒数')

    def handle(self, *args, **options):
        once = options['once']
        interval = options['interval']
        self.stdout.write(f'mqworker 启动 (once={once}, interval={interval})')
        while True:
            processed = self.run_once()
            if once:
                self.stdout.write(f'本轮处理 {processed} 个任务，退出')
                break
            if processed == 0:
                time.sleep(interval)

    def run_once(self):
        count = 0
        while True:
            task = self.fetch_task()
            if task is None:
                break
            self.execute_task(task)
            count += 1
        return count

    def fetch_task(self):
        with transaction.atomic():
            task = (
                MQTask.objects
                .select_for_update(skip_locked=True)
                .filter(status='pending', run_after__lte=timezone.now())
                .order_by('created_at')
                .first()
            )
            if task is None:
                return None
            task.status = 'running'
            task.started_at = timezone.now()
            task.save(update_fields=['status', 'started_at'])
            return task

    def execute_task(self, task):
        handler = HANDLERS.get(task.topic)
        try:
            if handler is None:
                raise ValueError(f'未注册的 topic: {task.topic}')
            result = handler(task.payload)
            task.status = 'done'
            task.result = str(result)
            task.finished_at = timezone.now()
            task.save(update_fields=['status', 'result', 'finished_at'])
            self.stdout.write(f'[done] {task.topic}#{task.pk}: {task.result}')
        except Exception as exc:
            traceback.print_exc()
            task.retries += 1
            task.result = f'{type(exc).__name__}: {exc}'[:500]
            task.finished_at = timezone.now()
            if task.retries >= 3:
                task.status = 'failed'
            else:
                task.status = 'pending'
                task.run_after = timezone.now() + timedelta(seconds=5)
            task.save(update_fields=['status', 'result', 'retries', 'run_after', 'finished_at'])
            self.stdout.write(f'[{task.status}] {task.topic}#{task.pk}: {task.result}')
