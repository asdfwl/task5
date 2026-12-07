"""口语跟读句子种子命令。

职责：导入口语跟读练习句子素材（幂等）。
关键接口/模型：Command（python manage.py seed_speaking）
"""
from django.core.management.base import BaseCommand

from apps.speaking.models import Sentence

SENTENCES = [
    {
        'id': 'sp-01',
        'text': 'Could you pick up the package on your way home?',
        'cn': '你回家路上能顺便取个快递吗？',
        'focus': '连读',
        'tip': 'pick up 的 p 与 u 连读，听起来像 "pi-cup"，不要逐词断开。',
        'level': 'B1',
        'duration': 9,
    },
    {
        'id': 'sp-02',
        'text': 'I thought the meeting was supposed to start at nine.',
        'cn': '我以为会议应该九点开始。',
        'focus': '弱读',
        'tip': 'was supposed to 里的 to 弱读成 /tə/，别把 to 读得很重。',
        'level': 'B1',
        'duration': 10,
    },
    {
        'id': 'sp-03',
        'text': 'We need to talk about the schedule before Friday.',
        'cn': '我们需要在周五之前谈谈日程。',
        'focus': '句尾降调',
        'tip': '句尾 Friday 自然降调，表示陈述结束，不要上扬成疑问语气。',
        'level': 'B1',
        'duration': 9,
    },
    {
        'id': 'sp-04',
        'text': 'Although the weather was terrible, everyone still showed up on time.',
        'cn': '尽管天气很糟，大家还是准时到场了。',
        'focus': '长句停顿',
        'tip': '在 although 引导的从句后停半拍，主句一口气说完更有层次。',
        'level': 'B2',
        'duration': 13,
    },
    {
        'id': 'sp-05',
        'text': 'If I had known earlier, I would have booked the earlier flight.',
        'cn': '如果我早点知道，就会订更早的航班了。',
        'focus': '连读',
        'tip': 'would have 连读成 "would-av"，had known 之间也几乎不停顿。',
        'level': 'B2',
        'duration': 12,
    },
    {
        'id': 'sp-06',
        'text': 'The presentation was clear, well organized, and surprisingly easy to follow.',
        'cn': '这场演示清晰、有条理，而且出人意料地容易跟上。',
        'focus': '长句停顿',
        'tip': '按意群在 clear 与 well organized 之后停顿，最后一段降调收尾。',
        'level': 'B2',
        'duration': 14,
    },
]


class Command(BaseCommand):
    help = '导入口语跟读练习句（幂等）'

    def handle(self, *args, **options):
        for index, data in enumerate(SENTENCES, start=1):
            Sentence.objects.update_or_create(
                id=data['id'],
                defaults={
                    'text': data['text'],
                    'cn': data['cn'],
                    'focus': data['focus'],
                    'tip': data['tip'],
                    'level': data['level'],
                    'duration': data['duration'],
                    'order': index,
                },
            )
        self.stdout.write(self.style.SUCCESS(
            f'口语跟读种子完成: {Sentence.objects.count()} 句'
        ))
