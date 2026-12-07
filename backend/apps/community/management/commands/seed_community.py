"""社区种子数据命令。

职责：导入学习小组与示例留言（幂等，可重复执行）。
关键接口/模型：Command（python manage.py seed_community）
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.community.models import Group, Post

GROUPS = [
    {
        'id': 'ielts-6.5',
        'name': '雅思 6.5 冲刺',
        'en': 'IELTS 6.5 SPRINT',
        'desc': '目标 6.5，每天打卡精听与写作批改，互相盯进度。',
        'tone': 'coral',
        'members_base': 1268,
    },
    {
        'id': 'daily-reading',
        'name': '每日精读',
        'en': 'DAILY READING',
        'desc': '每天一段外刊，读完用三句话复述，不求快只求读透。',
        'tone': 'teal',
        'members_base': 942,
    },
    {
        'id': 'speaking-lab',
        'name': '口语实验室',
        'en': 'SPEAKING LAB',
        'desc': '录音互评，练连读、停顿与语调，欢迎上传 30 秒跟读。',
        'tone': 'gold',
        'members_base': 735,
    },
    {
        'id': 'cet4-bootcamp',
        'name': '四级备考营',
        'en': 'CET-4 BOOTCAMP',
        'desc': '备战四级：高频词打卡、听力真题精听、作文模板互改。',
        'tone': 'teal',
        'members_base': 2086,
    },
]

POSTS = {
    'ielts-6.5': [
        ('陈知遥', '今天精听了剑桥 18 Test 2 的 Section 3，租房场景的同义替换是重灾区，建议把 rent / deposit / furnished 单独抄出来。'),
        ('林一舟', '写作 Task 2 练了教育类话题，论证段总是写不满。我的办法是先列三个分论点再动笔，效率高很多。'),
        ('周以宁', '打卡第 12 天。听力地图题先标方位词再听，正确率从 6/10 提到了 9/10。'),
        ('顾青禾', '有人一起练口语 Part 2 吗？我每天晚上 8 点在线，可以互相掐表。'),
    ],
    'daily-reading': [
        ('陈知遥', '今天读的是经济学人关于城市通勤的一篇，长句很多，我先拆主干再回看修饰成分。'),
        ('林一舟', '精读时把生词按「认识但用不出」和「完全不认识」分开记，前者只做搭配练习。'),
        ('周以宁', '三句话复述真的有用，逼着自己把输入转成输出，读完不再只记得几个单词。'),
        ('顾青禾', '分享一个方法：读完先不看原文，用中文讲一遍逻辑，再回去对照，理解会深很多。'),
    ],
    'speaking-lab': [
        ('陈知遥', '今天练了三句句尾降调，录音回放发现自己每个词都往上扬，听起来很没有底气。'),
        ('林一舟', '连读小抄：pick up / take it / not at all，先慢速拆开读三遍，再连贯说。'),
        ('周以宁', '跟读长句时先按意群划线，停顿放在意群之间，别在介词后面硬停。'),
        ('顾青禾', '录了 30 秒自我介绍，语速 3.4 词/秒有点赶，明天目标降到 2.6。'),
    ],
    'cet4-bootcamp': [
        ('陈知遥', '四级高频词今天背到第 6 天，把 abandon 和 desert 放一起记，辨析题少错了两个。'),
        ('林一舟', '听力 Section C 讲座题先做笔记符号系统，圈转折词，细节题命中率明显上来了。'),
        ('周以宁', '翻译题练了传统文化话题，"剪纸"paper-cutting 这类中国特色词建议单独建个词库。'),
        ('顾青禾', '作文互改发现大家都爱用 very，换成 extremely / remarkably 立马高级一档。'),
    ],
}


class Command(BaseCommand):
    help = '导入学习小组与种子留言（幂等）'

    def handle(self, *args, **options):
        now = timezone.now()
        for group_index, data in enumerate(GROUPS):
            group, _ = Group.objects.update_or_create(
                id=data['id'],
                defaults={
                    'name': data['name'],
                    'en': data['en'],
                    'desc': data['desc'],
                    'tone': data['tone'],
                    'members_base': data['members_base'],
                },
            )
            for post_index, (author_name, text) in enumerate(POSTS[data['id']]):
                post, _ = Post.objects.update_or_create(
                    group=group,
                    author_name=author_name,
                    text=text,
                    defaults={'likes_base': post_index * 3 + group_index},
                )
                post.created_at = now - timedelta(hours=2 + post_index * 5 + group_index)
                post.save(update_fields=['created_at'])
        self.stdout.write(self.style.SUCCESS(
            f'学习小组种子完成: {Group.objects.count()} 个小组 / {Post.objects.count()} 条留言'
        ))
