"""四级段落匹配专题种子命令。

职责：导入四级长篇阅读段落匹配专题试卷与题目（幂等）。
关键接口/模型：Command（python manage.py seed_topic_match）；需先运行 seed_exams
"""
from django.core.management.base import BaseCommand

from apps.exams.models import Paper, Question, Subject

PARAGRAPH_OPTIONS = [
    {'key': 'A', 'text': 'Paragraph A'},
    {'key': 'B', 'text': 'Paragraph B'},
    {'key': 'C', 'text': 'Paragraph C'},
    {'key': 'D', 'text': 'Paragraph D'},
    {'key': 'E', 'text': 'Paragraph E'},
]

REPAIR = (
    "The rise of repair cafés\n\n"
    "A. The first repair café opened in Amsterdam in 2009, when a journalist invited "
    "neighbours to bring broken appliances to a community centre one Saturday a month.\n\n"
    "B. A typical session lasts three hours. Visitors sign in, describe the fault, and are "
    "paired with a volunteer who works alongside them rather than for them, so that the owner "
    "learns what the repair involves.\n\n"
    "C. Electronic waste is now the fastest-growing waste stream in the world, with more than "
    "sixty million tonnes generated in a single year, of which only a fifth is formally "
    "collected and recycled.\n\n"
    "D. The model has limits. Volunteers struggle to obtain spare parts, because manufacturers "
    "rarely stock components for older models, and some devices are sealed in ways that make "
    "opening them impossible.\n\n"
    "E. Yet the social effect may matter as much as the environmental one: regular visitors "
    "report knowing far more of their neighbours than before, and several cafés now run "
    "language exchanges alongside the workbenches."
)

LIBRARIES = (
    "Public libraries in transition\n\n"
    "A. After a decade of budget cuts, many library services now operate with fewer staff than "
    "in 2010, even where opening hours have been extended.\n\n"
    "B. Digital lending has grown rapidly, and in some systems borrowed e-books now outnumber "
    "printed ones.\n\n"
    "C. A newer role has emerged around employment: several branches host weekly job clubs "
    "where advisers help residents write applications and practise interviews.\n\n"
    "D. Buildings themselves have changed, with quiet study rooms replacing rows of shelving "
    "and cafés occupying what was once the reference section.\n\n"
    "E. Staff training has shifted accordingly, away from cataloguing and towards coaching "
    "residents in the use of online services."
)

NIGHT_TRAINS = (
    "The return of night trains\n\n"
    "A. Sleeper services once linked most European capitals, but they were withdrawn one route "
    "at a time after budget airlines made short flights cheaper than a bed on rails.\n\n"
    "B. In 2021 a new generation of overnight trains began operating, starting with a Vienna to "
    "Paris service, and several more routes have opened each year since.\n\n"
    "C. Operators admit the economics remain difficult: a sleeping carriage carries fewer "
    "passengers than a seated one, staff costs are higher, and each train needs cleaning and "
    "restocking in the hours before departure.\n\n"
    "D. Environmental groups point out that a night train produces a fraction of the emissions "
    "of the equivalent short-haul flight, a comparison that has persuaded several employers to "
    "move staff travel onto rails.\n\n"
    "E. Travellers describe the appeal in simpler terms: you fall asleep after leaving one city "
    "centre and wake up in the middle of another, with no airport transfer at either end."
)

PAPERS = [
    {
        'id': 'cet4-topic-match-2025-06-1',
        'title': '2025年6月四级段落匹配真题第一套',
        'passage': REPAIR,
        'questions': [
            ('Which paragraph explains how the first repair café came about?', 'A',
             'A 段说明 2009 年一位记者邀请邻居把坏电器带到社区中心，由此诞生第一家修理咖啡馆。'),
            ('Which paragraph says how long a typical session lasts?', 'B',
             'B 段明确写道 "A typical session lasts three hours"。'),
            ('Which paragraph gives a figure for the amount of electronic waste?', 'C',
             'C 段给出每年六千万吨以上、仅五分之一被正式回收的数据。'),
            ('Which paragraph mentions a problem with obtaining spare parts?', 'D',
             'D 段说缺少备件、厂商不再生产旧型号零件，部分设备无法拆开。'),
            ('Which paragraph mentions a benefit for the local community?', 'E',
             'E 段指出常客比以前认识更多邻居，部分咖啡馆还顺带办语言角。'),
        ],
    },
    {
        'id': 'cet4-topic-match-2025-06-2',
        'title': '2025年6月四级段落匹配真题第二套',
        'passage': LIBRARIES,
        'questions': [
            ('Which paragraph mentions the effect of budget cuts on staffing?', 'A',
             'A 段说十年削减预算后，许多图书馆人手比 2010 年更少，即使开放时间延长。'),
            ('Which paragraph says digital borrowing has overtaken printed books in some places?', 'B',
             'B 段提到部分系统中借出的电子书数量已超过纸质书。'),
            ('Which paragraph describes help with finding work?', 'C',
             'C 段介绍每周举办的求职俱乐部，顾问帮居民写申请、练面试。'),
            ('Which paragraph describes changes to the building itself?', 'D',
             'D 段说安静自习室取代书架，咖啡馆占据原参考书区。'),
            ('Which paragraph mentions a change in staff training?', 'E',
             'E 段说培训重点从编目转向指导居民使用线上服务。'),
        ],
    },
    {
        'id': 'cet4-topic-match-2025-06-3',
        'title': '2025年6月四级段落匹配真题第三套',
        'passage': NIGHT_TRAINS,
        'questions': [
            ('Which paragraph explains why sleeper services were withdrawn?', 'A',
             'A 段说廉价航空让短途机票比卧铺票更便宜，卧铺线路被逐条取消。'),
            ('Which paragraph mentions new routes beginning in 2021?', 'B',
             'B 段提到 2021 年新一代夜车开行，首条为维也纳至巴黎，此后每年新增线路。'),
            ('Which paragraph discusses the cost difficulties of running night trains?', 'C',
             'C 段说明卧铺车厢载客少、人工成本高，出发前还需清洁补给。'),
            ('Which paragraph mentions an environmental argument?', 'D',
             'D 段指出夜车排放远低于同等短途航班，一些雇主因此改让员工坐火车出差。'),
            ('Which paragraph describes the experience from a traveller’s point of view?', 'E',
             'E 段描述夜里从一座城市中心出发、醒来已在另一座城市中心，两端都无需机场接驳。'),
        ],
    },
]


class Command(BaseCommand):
    help = '导入四六级专题训练的段落匹配专项（幂等）'

    def handle(self, *args, **options):
        subject = Subject.objects.filter(pk='cet46-topic').first()
        if subject is None:
            self.stdout.write('缺少四六级专题训练科目，请先运行 seed_exams')
            return

        papers = 0
        questions = 0
        for index, item in enumerate(PAPERS):
            paper, _ = Paper.objects.update_or_create(
                id=item['id'],
                defaults={
                    'subject': subject,
                    'title': item['title'],
                    'level': 'CET-4',
                    'exam': 'CET-4',
                    'year': 2025,
                    'month': 6,
                    'set_no': index + 1,
                    'section': '段落匹配',
                    'tag': '真题',
                    'minutes': 15,
                    'desc': '长篇阅读段落匹配：为每句陈述选出对应的段落。',
                    'passage': item['passage'],
                    'order': index,
                },
            )
            papers += 1
            for q_index, (stem, answer, explanation) in enumerate(item['questions']):
                Question.objects.update_or_create(
                    id=f"{item['id']}-q{q_index + 1:02d}",
                    defaults={
                        'paper': paper,
                        'order': q_index,
                        'section': '段落匹配',
                        'passage': item['passage'],
                        'stem': stem,
                        'options': PARAGRAPH_OPTIONS,
                        'answer': answer,
                        'explanation': explanation,
                    },
                )
                questions += 1

        # 新的段落匹配排在语法专项之前
        into = Paper.objects.filter(subject=subject).exclude(id__in=[p['id'] for p in PAPERS])
        for i, paper in enumerate(into.order_by('order', 'id')):
            paper.order = 100 + i
            paper.save(update_fields=['order'])

        self.stdout.write(f'段落匹配 {papers} 套，题目 {questions} 道')
