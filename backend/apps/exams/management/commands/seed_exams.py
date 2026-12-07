"""考试科目与真题练习卷种子命令。

职责：导入考试科目（四六级/雅思等）与专项练习试卷及题目（幂等）。
关键接口/模型：Command（python manage.py seed_exams）
"""
from datetime import date

from django.core.management.base import BaseCommand

from apps.exams.models import Paper, Question, Subject

SUBJECTS = [
    {
        'id': 'cet4',
        'name': '英语四级',
        'category': '大学考试',
        'desc': '大学英语四级考试',
        'badge': 'CET4',
        'exam_date': date(2026, 12, 12),
    },
    {
        'id': 'cet6',
        'name': '英语六级',
        'category': '大学考试',
        'desc': '大学英语六级考试',
        'badge': 'CET6',
        'exam_date': date(2026, 12, 12),
    },
    {
        'id': 'cet46-topic',
        'name': '四六级专题训练',
        'category': '大学考试',
        'desc': '按题型专项练习：词汇、语法、阅读、翻译',
        'badge': '专题训练',
        'exam_date': None,
    },
    {
        'id': 'ielts',
        'name': '雅思 IELTS',
        'category': '出国考试',
        'desc': '学术类阅读与词汇专项',
        'badge': 'IELTS',
        'exam_date': None,
    },
    {
        'id': 'toefl',
        'name': '托福 TOEFL',
        'category': '出国考试',
        'desc': '学术阅读与句子理解专项',
        'badge': 'TOEFL',
        'exam_date': None,
    },
]

PAPERS = [
    {
        'id': 'cet46-grammar',
        'subject': 'cet46-topic',
        'title': '四六级 · 语法与搭配专项',
        'level': 'CET-4/6',
        'exam': 'CET-4/6',
        'year': 2024,
        'month': 12,
        'section': '语法专项',
        'tag': '专题',
        'minutes': 6,
        'desc': '单句填空，集中考查非谓语、虚拟语气、倒装与主谓一致。',
        'passage': '',
        'questions': [
            {
                'id': 'cet46-g01',
                'stem': 'The report, ______ on data from twelve countries, was released last week.',
                'options': [
                    {'key': 'A', 'text': 'based'},
                    {'key': 'B', 'text': 'basing'},
                    {'key': 'C', 'text': 'to base'},
                    {'key': 'D', 'text': 'base'},
                ],
                'answer': 'A',
                'explanation': 'be based on 的被动含义，作后置定语用过去分词 based，相当于 which was based on。',
            },
            {
                'id': 'cet46-g02',
                'stem': 'It is high time that we ______ more attention to mental health.',
                'options': [
                    {'key': 'A', 'text': 'pay'},
                    {'key': 'B', 'text': 'paid'},
                    {'key': 'C', 'text': 'will pay'},
                    {'key': 'D', 'text': 'are paying'},
                ],
                'answer': 'B',
                'explanation': 'It is high time that 从句用虚拟语气，谓语用一般过去时（paid），表示“早该做某事”。',
            },
            {
                'id': 'cet46-g03',
                'stem': 'Not until the meeting was over ______ the truth.',
                'options': [
                    {'key': 'A', 'text': 'he learned'},
                    {'key': 'B', 'text': 'did he learn'},
                    {'key': 'C', 'text': 'he did learn'},
                    {'key': 'D', 'text': 'learned he'},
                ],
                'answer': 'B',
                'explanation': 'Not until 置于句首时主句部分倒装：助动词 did 提前，实义动词还原为原形 learn。',
            },
            {
                'id': 'cet46-g04',
                'stem': 'She is used to ______ up early, even on weekends.',
                'options': [
                    {'key': 'A', 'text': 'get'},
                    {'key': 'B', 'text': 'got'},
                    {'key': 'C', 'text': 'getting'},
                    {'key': 'D', 'text': 'gets'},
                ],
                'answer': 'C',
                'explanation': 'be used to 中的 to 是介词，后接动名词 getting；used to do 才表示“过去常常”。',
            },
            {
                'id': 'cet46-g05',
                'stem': 'The number of applicants ______ sharply over the past three years.',
                'options': [
                    {'key': 'A', 'text': 'have risen'},
                    {'key': 'B', 'text': 'has risen'},
                    {'key': 'C', 'text': 'have raised'},
                    {'key': 'D', 'text': 'has raised'},
                ],
                'answer': 'B',
                'explanation': 'the number of + 复数名词作主语，谓语用单数；rise 为不及物动词“上升”，raise 需要宾语。',
            },
        ],
    },
    {
        'id': 'ielts-2024-academic-reading',
        'subject': 'ielts',
        'title': '雅思 · 学术阅读（节选）',
        'level': 'IELTS',
        'exam': 'IELTS',
        'year': 2024,
        'month': 9,
        'section': 'Academic Reading',
        'tag': '真题',
        'minutes': 10,
        'desc': '城市绿地与公共健康，考查主旨、细节定位、词义与推断。',
        'passage': (
            'City planners have long assumed that parks are simply pleasant places to spend a '
            'weekend. A decade of epidemiological work suggests they are better understood as '
            'public health infrastructure. In a study tracking 40,000 residents of eight '
            'European cities, people living within 300 metres of a park reported lower levels '
            'of stress and visited their doctor less often than those living a kilometre away. '
            'The effect persisted after the researchers controlled for income, age and smoking.\n\n'
            'Why should proximity to grass and trees matter so much? The most persuasive '
            'explanation is not that green space encourages exercise \u2014 most park visitors, '
            'the study found, were sitting rather than running. Instead, the benefit appears to '
            'come from what psychologists call attention restoration: natural scenes give the '
            'brain\u2019s deliberate concentration a rest, allowing it to recover. Even a '
            'twenty-minute lunchtime walk among trees measurably improved performance on '
            'attention tasks.\n\n'
            'The policy implication is uncomfortable for cities short of land, where every '
            'hectare is contested by housing, transport and industry. Yet the study suggests '
            'that a small, well-placed park may deliver more health benefit per hectare than a '
            'large one on the outskirts.'
        ),
        'questions': [
            {
                'id': 'ielts-2024-a01',
                'stem': 'What is the main idea of the passage?',
                'options': [
                    {'key': 'A', 'text': 'Parks should be understood as public health infrastructure.'},
                    {'key': 'B', 'text': 'Parks mainly encourage people to exercise.'},
                    {'key': 'C', 'text': 'Green space raises the price of nearby housing.'},
                    {'key': 'D', 'text': 'Cities already have too much green space.'},
                ],
                'answer': 'A',
                'explanation': '首段直接点题：parks ... better understood as public health infrastructure，后文用研究证据支撑。',
            },
            {
                'id': 'ielts-2024-a02',
                'stem': 'What did the study find about park visitors?',
                'options': [
                    {'key': 'A', 'text': 'Most were exercising vigorously.'},
                    {'key': 'B', 'text': 'Most were sitting rather than running.'},
                    {'key': 'C', 'text': 'Most lived more than a kilometre away.'},
                    {'key': 'D', 'text': 'Most were over sixty years old.'},
                ],
                'answer': 'B',
                'explanation': '第 2 段：most park visitors ... were sitting rather than running，这正是作者排除“运动说”的依据。',
            },
            {
                'id': 'ielts-2024-a03',
                'stem': 'The phrase "attention restoration" refers to ______.',
                'options': [
                    {'key': 'A', 'text': 'the brain recovering its capacity to concentrate'},
                    {'key': 'B', 'text': 'repairing damaged public parks'},
                    {'key': 'C', 'text': 'following doctors\u2019 advice carefully'},
                    {'key': 'D', 'text': 'a government programme of repairs'},
                ],
                'answer': 'A',
                'explanation': '原文解释为 natural scenes give the brain\u2019s deliberate concentration a rest, allowing it to recover，即注意力恢复。',
            },
            {
                'id': 'ielts-2024-a04',
                'stem': 'Which factor was NOT controlled for in the study?',
                'options': [
                    {'key': 'A', 'text': 'Income'},
                    {'key': 'B', 'text': 'Age'},
                    {'key': 'C', 'text': 'Smoking'},
                    {'key': 'D', 'text': 'Occupation'},
                ],
                'answer': 'D',
                'explanation': '第 1 段末列出 controlled for income, age and smoking，未提及职业，故选 D。',
            },
            {
                'id': 'ielts-2024-a05',
                'stem': 'What can be inferred about cities with limited land?',
                'options': [
                    {'key': 'A', 'text': 'They should abandon plans for green space.'},
                    {'key': 'B', 'text': 'They face a difficult trade-off in allocating land.'},
                    {'key': 'C', 'text': 'They cannot improve public health at all.'},
                    {'key': 'D', 'text': 'They should build more car parks instead.'},
                ],
                'answer': 'B',
                'explanation': '末段说 every hectare is contested by housing, transport and industry，说明土地分配上存在艰难取舍。',
            },
        ],
    },
    {
        'id': 'toefl-2024-reading',
        'subject': 'toefl',
        'title': '托福 · 阅读（节选）',
        'level': 'TOEFL',
        'exam': 'TOEFL',
        'year': 2024,
        'month': 8,
        'section': 'Reading',
        'tag': '真题',
        'minutes': 10,
        'desc': '鸟类迁徙的导航机制，考查词汇题、细节题、修辞目的与推理。',
        'passage': (
            'Until recently, the navigation of migrating birds was described in almost mystical '
            'terms. Satellite tracking has replaced speculation with data, and the picture that '
            'emerges is of an animal performing several independent calculations at once. A '
            'thrush released in Switzerland and recovered in Spain had evidently combined a '
            'magnetic compass, a memory of landmarks, and an internal clock that corrected for '
            'the movement of the sun. Remove any one of these and the bird still departs on '
            'schedule, but arrives in the wrong place.\n\n'
            'What tracking has not settled is how the youngest birds learn the route. In some '
            'species, young birds follow adults and memorise the path. In others, first-year '
            'birds depart alone, which would be impossible if the route had to be learned. The '
            'most economical explanation is that the direction and duration of travel are '
            'inherited, while local adjustments are learned \u2014 a division of labour that '
            'lets a species respond quickly to a changing climate without abandoning its route '
            'entirely.'
        ),
        'questions': [
            {
                'id': 'toefl-2024-r01',
                'stem': 'What does the passage say about satellite tracking?',
                'options': [
                    {'key': 'A', 'text': 'It replaced speculation with data.'},
                    {'key': 'B', 'text': 'It proved that instinct is the only factor.'},
                    {'key': 'C', 'text': 'It showed that birds never make mistakes.'},
                    {'key': 'D', 'text': 'It was abandoned by researchers.'},
                ],
                'answer': 'A',
                'explanation': '第 1 段第 2 句：Satellite tracking has replaced speculation with data。',
            },
            {
                'id': 'toefl-2024-r02',
                'stem': 'The word "economical" in the passage is closest in meaning to ______.',
                'options': [
                    {'key': 'A', 'text': 'inexpensive in price'},
                    {'key': 'B', 'text': 'simple and efficient as an explanation'},
                    {'key': 'C', 'text': 'related to financial policy'},
                    {'key': 'D', 'text': 'wasteful of resources'},
                ],
                'answer': 'B',
                'explanation': '此处 economical 修饰 explanation，指“最简约、最省事的解释”，非价格含义。',
            },
            {
                'id': 'toefl-2024-r03',
                'stem': 'According to the passage, removing one navigation cue results in ______.',
                'options': [
                    {'key': 'A', 'text': 'the bird refusing to depart'},
                    {'key': 'B', 'text': 'the bird arriving in the wrong place'},
                    {'key': 'C', 'text': 'the bird returning home immediately'},
                    {'key': 'D', 'text': 'the bird changing its species'},
                ],
                'answer': 'B',
                'explanation': '原文：Remove any one of these and the bird still departs on schedule, but arrives in the wrong place。',
            },
            {
                'id': 'toefl-2024-r04',
                'stem': 'What question remains unresolved according to the passage?',
                'options': [
                    {'key': 'A', 'text': 'How the youngest birds learn the route.'},
                    {'key': 'B', 'text': 'Whether birds migrate at all.'},
                    {'key': 'C', 'text': 'Where thrushes spend the winter.'},
                    {'key': 'D', 'text': 'How fast migrating birds fly.'},
                ],
                'answer': 'A',
                'explanation': '第 2 段首句：What tracking has not settled is how the youngest birds learn the route。',
            },
            {
                'id': 'toefl-2024-r05',
                'stem': 'What is the author\u2019s main purpose in the passage?',
                'options': [
                    {'key': 'A', 'text': 'To summarise current understanding of birds\u2019 navigation.'},
                    {'key': 'B', 'text': 'To argue that migration is mystical.'},
                    {'key': 'C', 'text': 'To describe a single laboratory experiment.'},
                    {'key': 'D', 'text': 'To criticise satellite technology.'},
                ],
                'answer': 'A',
                'explanation': '全文先讲指南针/地标/生物钟的组合机制，再讲尚未解决的幼鸟学习问题，属于对现有认识的综述。',
            },
        ],
    },
]


class Command(BaseCommand):
    help = '导入真题练习试卷与题目（幂等）'

    def handle(self, *args, **options):
        subjects = {}
        for index, item in enumerate(SUBJECTS):
            fields = dict(item)
            fields['order'] = index
            subject, _ = Subject.objects.update_or_create(id=item['id'], defaults=fields)
            subjects[item['id']] = subject

        papers = 0
        questions = 0
        for index, item in enumerate(PAPERS):
            questions_data = item['questions']
            fields = {k: v for k, v in item.items() if k != 'questions'}
            fields['subject'] = subjects[fields['subject']]
            fields['order'] = index
            paper, _ = Paper.objects.update_or_create(id=item['id'], defaults=fields)
            papers += 1
            for q_index, q in enumerate(questions_data):
                Question.objects.update_or_create(
                    id=q['id'],
                    defaults={
                        'paper': paper,
                        'order': q_index,
                        'stem': q['stem'],
                        'options': q['options'],
                        'answer': q['answer'],
                        'explanation': q['explanation'],
                    },
                )
                questions += 1
        self.stdout.write(f'科目 {len(subjects)} 个，试卷 {papers} 套，题目 {questions} 道')
