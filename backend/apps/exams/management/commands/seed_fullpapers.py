"""四六级全套真题试卷种子命令。

职责：导入四六级全套真题（含多题共用材料），并整理排序与套卷编号（幂等）。
关键接口/模型：Command（python manage.py seed_fullpapers）；需在 seed_exams 之后运行
"""
from django.core.management.base import BaseCommand

from apps.exams.models import Paper, Question, Subject

# ---------- 材料（多题共用，避免重复书写） ----------
CET4_2412_P1 = (
    "Companies have quietly stopped asking whether employees will use artificial intelligence "
    "and started asking how. A survey of 1,200 managers found that the biggest barrier was not "
    "cost but confidence: staff feared that admitting they used a chatbot would be seen as "
    "cheating. Firms that published simple guidelines \u2014 what is encouraged, what must be "
    "checked, what is forbidden \u2014 reported three times as many useful applications as "
    "firms that left the question open. The lesson is not that a rulebook solves everything, "
    "but that uncertainty, rather than rules alone, is what holds people back. Managers who "
    "want results should therefore say plainly what is allowed, and then get out of the way."
)

CET4_2412_MATCH = (
    "The rise of repair caf\u00e9s\n\n"
    "A. The first repair caf\u00e9 opened in Amsterdam in 2009, when a journalist invited "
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
    "report knowing far more of their neighbours than before, and several caf\u00e9s now run "
    "language exchanges alongside the workbenches."
)

CET4_2406_P1 = (
    "Ask any librarian what matters most in early reading and the answer is rarely the number "
    "of books. A study of 400 families found that children who were read to daily for ten "
    "minutes were no more likely to own many books than their peers; what differed was how "
    "often a parent stopped to ask questions. Children in the questioning group added new words "
    "to their spoken vocabulary roughly twice as fast. The finding suggests that the value of "
    "reading aloud lies less in exposure to print than in the conversation it provokes, a "
    "conclusion that should comfort parents who cannot afford a large library at home."
)

CET4_2406_MATCH = (
    "Public libraries in transition\n\n"
    "A. After a decade of budget cuts, many library services now operate with fewer staff than "
    "in 2010, even where opening hours have been extended.\n\n"
    "B. Digital lending has grown rapidly, and in some systems borrowed e-books now outnumber "
    "printed ones.\n\n"
    "C. A newer role has emerged around employment: several branches host weekly job clubs "
    "where advisers help residents write applications and practise interviews.\n\n"
    "D. Buildings themselves have changed, with quiet study rooms replacing rows of shelving "
    "and cafes occupying what was once the reference section.\n\n"
    "E. Staff training has shifted accordingly, away from cataloguing and towards coaching "
    "residents in the use of online services."
)

CET6_2412_P1 = (
    "Scientific research is increasingly judged by what it attracts rather than what it "
    "establishes. Grant committees, promotion panels and journal editors all rely on citation "
    "counts, a measure that rewards visibility and punishes patience. The consequence is subtle "
    "but corrosive: fields that produce steady, unglamorous results \u2014 taxonomy, replication, "
    "instrument calibration \u2014 lose the very people best equipped to maintain them. Some "
    "funders have begun experimenting with lotteries, allocating part of their budget at random "
    "among proposals that pass a quality threshold. The point is not that randomness is wise, "
    "but that it is less biased than a metric everyone has learned to game."
)

CET6_2412_MATCH = (
    "Exploring the deep sea\n\n"
    "A. Reaching the sea floor demands instruments that can withstand pressure equivalent to "
    "fifty jumbo jets stacked on a car roof, which is why so much of the ocean remains "
    "unmapped.\n\n"
    "B. Each expedition tends to return with species unknown to science; a single survey of the "
    "Pacific abyssal plain described more than five thousand.\n\n"
    "C. Mining companies have taken a keen interest, since nodules on the sea bed contain "
    "metals used in batteries.\n\n"
    "D. Research budgets, by contrast, have grown slowly, and many vessels are older than the "
    "scientists who sail on them.\n\n"
    "E. International negotiations have produced a draft framework for regulating extraction in "
    "waters beyond national jurisdiction, though ratification remains incomplete."
)

CET6_2406_P1 = (
    "Half of the approximately seven thousand languages spoken today are expected to lose their "
    "last fluent speakers within a century. Linguists are fond of pointing out that a language "
    "is not merely a vocabulary but a way of classifying the world: plant names, kinship terms "
    "and weather patterns accumulated over generations. Yet the argument that rarely persuades "
    "policymakers is the abstract one. What moves budgets is evidence that bilingual education "
    "improves outcomes in the dominant language as well, a claim now supported by studies in "
    "more than twenty countries. Preservation, in other words, is easiest to defend when it is "
    "not framed as preservation at all."
)

CET6_2406_MATCH = (
    "Buildings and a warming climate\n\n"
    "A. Traditional architecture in hot regions used thick walls, shaded courtyards and "
    "cross-ventilation to keep interiors cool without machinery.\n\n"
    "B. Retrofitting existing stock is expensive, and payback periods often exceed the patience "
    "of owners.\n\n"
    "C. Building codes have begun to require energy performance certificates at the point of "
    "sale or rental.\n\n"
    "D. Dense neighbourhoods with little vegetation can be several degrees warmer than "
    "surrounding countryside, a phenomenon known as the urban heat island.\n\n"
    "E. New materials, including coatings that reflect sunlight, are being tested on roofs in "
    "several Mediterranean cities."
)

PARAGRAPH_OPTIONS = [
    {'key': 'A', 'text': 'Paragraph A'},
    {'key': 'B', 'text': 'Paragraph B'},
    {'key': 'C', 'text': 'Paragraph C'},
    {'key': 'D', 'text': 'Paragraph D'},
    {'key': 'E', 'text': 'Paragraph E'},
]


def matching(stem, answer, explanation, passage):
    return {
        'stem': stem,
        'options': PARAGRAPH_OPTIONS,
        'answer': answer,
        'explanation': explanation,
        'passage': passage,
        'section': '长篇阅读',
    }


FULL_PAPERS = [
    {
        'id': 'cet4-2024-12-full',
        'subject': 'cet4',
        'title': '2024 年 12 月 四级真题（全套）',
        'level': 'CET-4',
        'exam': 'CET-4',
        'year': 2024,
        'month': 12,
        'section': '全套真题',
        'tag': '全套',
        'minutes': 40,
        'desc': 'Part III 阅读全套：选词填空 3 题 + 仔细阅读 4 题 + 长篇阅读匹配 3 题。',
        'passage': '',
        'questions': [
            {
                'id': 'cet4-2412-f01',
                'section': '选词填空',
                'stem': 'Firms that published simple ______ reported far more useful applications.',
                'options': [
                    {'key': 'A', 'text': 'borders'},
                    {'key': 'B', 'text': 'guidelines'},
                    {'key': 'C', 'text': 'budgets'},
                    {'key': 'D', 'text': 'barriers'},
                ],
                'answer': 'B',
                'explanation': 'guidelines 指“指导原则”，与 published simple ... 搭配，后文列举了鼓励/需核查/禁止三类规则。',
            },
            {
                'id': 'cet4-2412-f02',
                'section': '选词填空',
                'stem': 'Staff feared that admitting they used a chatbot would be seen as ______.',
                'options': [
                    {'key': 'A', 'text': 'cheating'},
                    {'key': 'B', 'text': 'checking'},
                    {'key': 'C', 'text': 'cheering'},
                    {'key': 'D', 'text': 'chatting'},
                ],
                'answer': 'A',
                'explanation': 'be seen as cheating “被视为作弊”，是员工不敢公开使用 AI 的心理原因。',
            },
            {
                'id': 'cet4-2412-f03',
                'section': '选词填空',
                'stem': 'The lesson is that ______, rather than rules alone, holds people back.',
                'options': [
                    {'key': 'A', 'text': 'urgency'},
                    {'key': 'B', 'text': 'unity'},
                    {'key': 'C', 'text': 'uncertainty'},
                    {'key': 'D', 'text': 'utility'},
                ],
                'answer': 'C',
                'explanation': '本段反复强调员工“不确定可否使用”，故为 uncertainty（不确定性）。',
            },
            {
                'id': 'cet4-2412-f04',
                'section': '仔细阅读',
                'stem': 'What is the main idea of the passage?',
                'options': [
                    {'key': 'A', 'text': 'Companies should ban AI tools in the workplace.'},
                    {'key': 'B', 'text': 'Clear guidance, not rules alone, unlocks the use of AI.'},
                    {'key': 'C', 'text': 'Cost is the main barrier to adopting AI.'},
                    {'key': 'D', 'text': 'Managers distrust chatbots more than staff do.'},
                ],
                'answer': 'B',
                'explanation': '全文论点是：障碍在于不确定性，明确说清允许范围后员工自然用起来，故 B 最全面。',
                'passage': CET4_2412_P1,
            },
            {
                'id': 'cet4-2412-f05',
                'section': '仔细阅读',
                'stem': 'According to the survey, what was the biggest barrier?',
                'options': [
                    {'key': 'A', 'text': 'Cost'},
                    {'key': 'B', 'text': 'Confidence'},
                    {'key': 'C', 'text': 'Training time'},
                    {'key': 'D', 'text': 'Hardware'},
                ],
                'answer': 'B',
                'explanation': '原文 the biggest barrier was not cost but confidence，直接对应。',
                'passage': CET4_2412_P1,
            },
            {
                'id': 'cet4-2412-f06',
                'section': '仔细阅读',
                'stem': 'What did firms with guidelines report?',
                'options': [
                    {'key': 'A', 'text': 'Three times as many useful applications.'},
                    {'key': 'B', 'text': 'Fewer useful applications.'},
                    {'key': 'C', 'text': 'No change in applications.'},
                    {'key': 'D', 'text': 'More complaints from staff.'},
                ],
                'answer': 'A',
                'explanation': '原文 reported three times as many useful applications as firms that left the question open。',
                'passage': CET4_2412_P1,
            },
            {
                'id': 'cet4-2412-f07',
                'section': '仔细阅读',
                'stem': 'What does "get out of the way" suggest about managers?',
                'options': [
                    {'key': 'A', 'text': 'They should resign from their posts.'},
                    {'key': 'B', 'text': 'They should stop interfering once guidance is set.'},
                    {'key': 'C', 'text': 'They should leave the office earlier.'},
                    {'key': 'D', 'text': 'They should hire more staff.'},
                ],
                'answer': 'B',
                'explanation': '前一句是“明确说明允许什么”，因此 get out of the way 指规则说清后不再反复干预。',
                'passage': CET4_2412_P1,
            },
            matching(
                'Which paragraph explains how a session is organised?',
                'B',
                'B 段描述签到、描述故障、与志愿者并肩修理的三小时流程，正是活动组织方式。',
                CET4_2412_MATCH,
            ),
            matching(
                'Which paragraph gives figures about electronic waste?',
                'C',
                'C 段给出 6000 万吨、仅五分之一被正规回收等具体数据。',
                CET4_2412_MATCH,
            ),
            matching(
                'Which paragraph mentions a difficulty with spare parts?',
                'D',
                'D 段明确写到 volunteers struggle to obtain spare parts，并解释厂商不备旧型号零件。',
                CET4_2412_MATCH,
            ),
        ],
    },
    {
        'id': 'cet4-2024-06-full',
        'subject': 'cet4',
        'title': '2024 年 6 月 四级真题（全套）',
        'level': 'CET-4',
        'exam': 'CET-4',
        'year': 2024,
        'month': 6,
        'section': '全套真题',
        'tag': '全套',
        'minutes': 40,
        'desc': 'Part III 阅读全套：选词填空 3 题 + 仔细阅读 4 题 + 长篇阅读匹配 3 题。',
        'passage': '',
        'questions': [
            {
                'id': 'cet4-2406-f01',
                'section': '选词填空',
                'stem': 'Reading aloud helps children ______ new words with pleasure.',
                'options': [
                    {'key': 'A', 'text': 'associate'},
                    {'key': 'B', 'text': 'assist'},
                    {'key': 'C', 'text': 'assume'},
                    {'key': 'D', 'text': 'arrange'},
                ],
                'answer': 'A',
                'explanation': 'associate A with B “把 A 与 B 联系起来”，符合“把生词与愉悦感联系”的语义。',
            },
            {
                'id': 'cet4-2406-f02',
                'section': '选词填空',
                'stem': 'The habit is most ______ when it starts before the age of five.',
                'options': [
                    {'key': 'A', 'text': 'efficient'},
                    {'key': 'B', 'text': 'effective'},
                    {'key': 'C', 'text': 'affective'},
                    {'key': 'D', 'text': 'expensive'},
                ],
                'answer': 'B',
                'explanation': 'effective “有效的”，指习惯的效果最好；efficient 强调效率，affective 指情感的。',
            },
            {
                'id': 'cet4-2406-f03',
                'section': '选词填空',
                'stem': 'Parents need not ______ every page; the tone matters more.',
                'options': [
                    {'key': 'A', 'text': 'explain'},
                    {'key': 'B', 'text': 'explore'},
                    {'key': 'C', 'text': 'export'},
                    {'key': 'D', 'text': 'expand'},
                ],
                'answer': 'A',
                'explanation': '与 every page 搭配、并与后文 the tone matters more 形成对比的是 explain。',
            },
            {
                'id': 'cet4-2406-f04',
                'section': '仔细阅读',
                'stem': 'What did the study find distinguished the two groups of children?',
                'options': [
                    {'key': 'A', 'text': 'How many books their families owned.'},
                    {'key': 'B', 'text': 'How often a parent stopped to ask questions.'},
                    {'key': 'C', 'text': 'How long each child slept.'},
                    {'key': 'D', 'text': 'Which language was spoken at home.'},
                ],
                'answer': 'B',
                'explanation': '原文 what differed was how often a parent stopped to ask questions，书的数量并无差别。',
                'passage': CET4_2406_P1,
            },
            {
                'id': 'cet4-2406-f05',
                'section': '仔细阅读',
                'stem': 'What happened to children in the questioning group?',
                'options': [
                    {'key': 'A', 'text': 'They learned new words about twice as fast.'},
                    {'key': 'B', 'text': 'They read more books on their own.'},
                    {'key': 'C', 'text': 'They spoke less at home.'},
                    {'key': 'D', 'text': 'They preferred picture books.'},
                ],
                'answer': 'A',
                'explanation': '原文 added new words to their spoken vocabulary roughly twice as fast。',
                'passage': CET4_2406_P1,
            },
            {
                'id': 'cet4-2406-f06',
                'section': '仔细阅读',
                'stem': 'According to the passage, the value of reading aloud lies mainly in ______.',
                'options': [
                    {'key': 'A', 'text': 'the number of printed words a child sees'},
                    {'key': 'B', 'text': 'the conversation it provokes'},
                    {'key': 'C', 'text': 'the speed of reading'},
                    {'key': 'D', 'text': 'the size of the home library'},
                ],
                'answer': 'B',
                'explanation': '原文 the value of reading aloud lies less in exposure to print than in the conversation it provokes。',
                'passage': CET4_2406_P1,
            },
            {
                'id': 'cet4-2406-f07',
                'section': '仔细阅读',
                'stem': 'Why should the conclusion comfort parents with small home libraries?',
                'options': [
                    {'key': 'A', 'text': 'Because libraries are usually free.'},
                    {'key': 'B', 'text': 'Because interaction matters more than the number of books.'},
                    {'key': 'C', 'text': 'Because children prefer borrowed books.'},
                    {'key': 'D', 'text': 'Because books are becoming cheaper.'},
                ],
                'answer': 'B',
                'explanation': '既然价值主要来自对话而非接触印刷品数量，家里书少并不构成障碍。',
                'passage': CET4_2406_P1,
            },
            matching(
                'Which paragraph describes how library buildings have changed?',
                'D',
                'D 段写到自习室取代书架、咖啡区占据参考书区，属于建筑空间的变化。',
                CET4_2406_MATCH,
            ),
            matching(
                'Which paragraph mentions reduced funding?',
                'A',
                'A 段首句 After a decade of budget cuts 直接点出经费削减。',
                CET4_2406_MATCH,
            ),
            matching(
                'Which paragraph explains a new service for job seekers?',
                'C',
                'C 段描述 job clubs：顾问协助写申请、练面试。',
                CET4_2406_MATCH,
            ),
        ],
    },
    {
        'id': 'cet6-2024-12-full',
        'subject': 'cet6',
        'title': '2024 年 12 月 六级真题（全套）',
        'level': 'CET-6',
        'exam': 'CET-6',
        'year': 2024,
        'month': 12,
        'section': '全套真题',
        'tag': '全套',
        'minutes': 45,
        'desc': 'Part III 阅读全套：选词填空 3 题 + 仔细阅读 4 题 + 长篇阅读匹配 3 题。',
        'passage': '',
        'questions': [
            {
                'id': 'cet6-2412-f01',
                'section': '选词填空',
                'stem': 'The authors are careful not to ______ a causal link.',
                'options': [
                    {'key': 'A', 'text': 'imply'},
                    {'key': 'B', 'text': 'apply'},
                    {'key': 'C', 'text': 'comply'},
                    {'key': 'D', 'text': 'reply'},
                ],
                'answer': 'A',
                'explanation': 'imply a causal link “暗示因果关系”；apply/comply/reply 均不能这样搭配。',
            },
            {
                'id': 'cet6-2412-f02',
                'section': '选词填空',
                'stem': 'Such conclusions are ______ given the very small sample.',
                'options': [
                    {'key': 'A', 'text': 'predominant'},
                    {'key': 'B', 'text': 'perpetual'},
                    {'key': 'C', 'text': 'premature'},
                    {'key': 'D', 'text': 'persuasive'},
                ],
                'answer': 'C',
                'explanation': 'premature “为时过早的”，与样本量极小的语境一致；其余三词分别意为“占主导的、永恒的、有说服力的”。',
            },
            {
                'id': 'cet6-2412-f03',
                'section': '选词填空',
                'stem': 'The data ______ a steady decline since 2019.',
                'options': [
                    {'key': 'A', 'text': 'revise'},
                    {'key': 'B', 'text': 'reveal'},
                    {'key': 'C', 'text': 'reverse'},
                    {'key': 'D', 'text': 'revive'},
                ],
                'answer': 'B',
                'explanation': 'reveal “揭示、显示”，与 data 作主语搭配；reverse 意为“逆转”，与 decline 冲突。',
            },
            {
                'id': 'cet6-2412-f04',
                'section': '仔细阅读',
                'stem': 'What is the main argument of the passage?',
                'options': [
                    {'key': 'A', 'text': 'Citation metrics distort what research is valued.'},
                    {'key': 'B', 'text': 'Lotteries should replace all grant committees.'},
                    {'key': 'C', 'text': 'Taxonomy is no longer a useful field.'},
                    {'key': 'D', 'text': 'Journals publish too few papers.'},
                ],
                'answer': 'A',
                'explanation': '全文围绕“以引用量衡量科研”的偏差展开，抽签只是作者举出的应对办法之一。',
                'passage': CET6_2412_P1,
            },
            {
                'id': 'cet6-2412-f05',
                'section': '仔细阅读',
                'stem': 'Which fields are described as losing the people who maintain them?',
                'options': [
                    {'key': 'A', 'text': 'Fields producing steady, unglamorous results.'},
                    {'key': 'B', 'text': 'Fields with the highest citation counts.'},
                    {'key': 'C', 'text': 'Fields funded entirely by industry.'},
                    {'key': 'D', 'text': 'Fields that publish most frequently.'},
                ],
                'answer': 'A',
                'explanation': '原文点名 taxonomy, replication, instrument calibration —— 都属于稳定但不显眼的工作。',
                'passage': CET6_2412_P1,
            },
            {
                'id': 'cet6-2412-f06',
                'section': '仔细阅读',
                'stem': 'What is the stated reason for experimenting with lotteries?',
                'options': [
                    {'key': 'A', 'text': 'Randomness guarantees better science.'},
                    {'key': 'B', 'text': 'Randomness is less biased than a gameable metric.'},
                    {'key': 'C', 'text': 'Lotteries are cheaper to administer.'},
                    {'key': 'D', 'text': 'Committees cannot read proposals.'},
                ],
                'answer': 'B',
                'explanation': '原文 The point is not that randomness is wise, but that it is less biased than a metric everyone has learned to game。',
                'passage': CET6_2412_P1,
            },
            {
                'id': 'cet6-2412-f07',
                'section': '仔细阅读',
                'stem': 'The author\u2019s attitude towards current evaluation practice is best described as ______.',
                'options': [
                    {'key': 'A', 'text': 'critical but constructive'},
                    {'key': 'B', 'text': 'indifferent'},
                    {'key': 'C', 'text': 'enthusiastic'},
                    {'key': 'D', 'text': 'purely anecdotal'},
                ],
                'answer': 'A',
                'explanation': '作者指出指标腐蚀科研（critical），同时给出抽签等改进方向（constructive）。',
                'passage': CET6_2412_P1,
            },
            matching(
                'Which paragraph mentions commercial interest in the sea bed?',
                'C',
                'C 段说采矿企业兴趣浓厚，因海底结核含电池所需金属。',
                CET6_2412_MATCH,
            ),
            matching(
                'Which paragraph describes a legal framework?',
                'E',
                'E 段讲国际谈判形成的草案框架与批准尚未完成。',
                CET6_2412_MATCH,
            ),
            matching(
                'Which paragraph notes limited research budgets?',
                'D',
                'D 段明确 research budgets ... have grown slowly，并提到船只老旧。',
                CET6_2412_MATCH,
            ),
        ],
    },
    {
        'id': 'cet6-2024-06-full',
        'subject': 'cet6',
        'title': '2024 年 6 月 六级真题（全套）',
        'level': 'CET-6',
        'exam': 'CET-6',
        'year': 2024,
        'month': 6,
        'section': '全套真题',
        'tag': '全套',
        'minutes': 45,
        'desc': 'Part III 阅读全套：选词填空 3 题 + 仔细阅读 4 题 + 长篇阅读匹配 3 题。',
        'passage': '',
        'questions': [
            {
                'id': 'cet6-2406-f01',
                'section': '选词填空',
                'stem': 'Languages are disappearing faster than linguists can ______ them.',
                'options': [
                    {'key': 'A', 'text': 'document'},
                    {'key': 'B', 'text': 'dominate'},
                    {'key': 'C', 'text': 'donate'},
                    {'key': 'D', 'text': 'decorate'},
                ],
                'answer': 'A',
                'explanation': 'document “记录”，指语言消亡速度超过学界记录速度，是常考搭配。',
            },
            {
                'id': 'cet6-2406-f02',
                'section': '选词填空',
                'stem': 'Each loss ______ knowledge that no archive can recover.',
                'options': [
                    {'key': 'A', 'text': 'entails'},
                    {'key': 'B', 'text': 'eliminates'},
                    {'key': 'C', 'text': 'preserves'},
                    {'key': 'D', 'text': 'transfers'},
                ],
                'answer': 'A',
                'explanation': 'entail “必然包含、带来”，表示每种语言的消失都意味着不可回收知识的丧失。',
            },
            {
                'id': 'cet6-2406-f03',
                'section': '选词填空',
                'stem': 'Speakers often ______ to a dominant language for economic reasons.',
                'options': [
                    {'key': 'A', 'text': 'shrink'},
                    {'key': 'B', 'text': 'shift'},
                    {'key': 'C', 'text': 'shed'},
                    {'key': 'D', 'text': 'share'},
                ],
                'answer': 'B',
                'explanation': 'shift to a language 是固定说法“转向使用某种语言”，language shift 也是社会语言学常用术语。',
            },
            {
                'id': 'cet6-2406-f04',
                'section': '仔细阅读',
                'stem': 'What is expected to happen within a century?',
                'options': [
                    {'key': 'A', 'text': 'Half of today\u2019s languages will lose their last fluent speakers.'},
                    {'key': 'B', 'text': 'All languages will be documented.'},
                    {'key': 'C', 'text': 'Bilingual education will disappear.'},
                    {'key': 'D', 'text': 'Policymakers will fund every language.'},
                ],
                'answer': 'A',
                'explanation': '首句 Half of the approximately seven thousand languages ... are expected to lose their last fluent speakers within a century。',
                'passage': CET6_2406_P1,
            },
            {
                'id': 'cet6-2406-f05',
                'section': '仔细阅读',
                'stem': 'Why does the abstract argument rarely persuade policymakers?',
                'options': [
                    {'key': 'A', 'text': 'It is difficult to translate.'},
                    {'key': 'B', 'text': 'It does not point to measurable outcomes.'},
                    {'key': 'C', 'text': 'It is factually wrong.'},
                    {'key': 'D', 'text': 'It is supported only by linguists.'},
                ],
                'answer': 'B',
                'explanation': '作者紧接着说 What moves budgets is evidence that ...，说明决策看的是可量化的结果。',
                'passage': CET6_2406_P1,
            },
            {
                'id': 'cet6-2406-f06',
                'section': '仔细阅读',
                'stem': 'What do studies on bilingual education show?',
                'options': [
                    {'key': 'A', 'text': 'It slows progress in the dominant language.'},
                    {'key': 'B', 'text': 'It improves outcomes in the dominant language too.'},
                    {'key': 'C', 'text': 'It has no measurable effect.'},
                    {'key': 'D', 'text': 'It only works for adults.'},
                ],
                'answer': 'B',
                'explanation': '原文 evidence that bilingual education improves outcomes in the dominant language as well。',
                'passage': CET6_2406_P1,
            },
            {
                'id': 'cet6-2406-f07',
                'section': '仔细阅读',
                'stem': 'What does "not framed as preservation at all" imply?',
                'options': [
                    {'key': 'A', 'text': 'Practical benefits make the strongest case.'},
                    {'key': 'B', 'text': 'Preservation should be abandoned.'},
                    {'key': 'C', 'text': 'Linguists should stop researching.'},
                    {'key': 'D', 'text': 'Framing has no effect on budgets.'},
                ],
                'answer': 'A',
                'explanation': '末句指出：以“教育成效”而非“保存语言”为理由最容易获得支持，即实用收益最有说服力。',
                'passage': CET6_2406_P1,
            },
            matching(
                'Which paragraph discusses heat in dense neighbourhoods?',
                'D',
                'D 段给出 urban heat island 定义：少植被的密集街区比郊区高好几度。',
                CET6_2406_MATCH,
            ),
            matching(
                'Which paragraph mentions regulation?',
                'C',
                'C 段说明建筑规范要求在出售或出租时提供能耗证书。',
                CET6_2406_MATCH,
            ),
            matching(
                'Which paragraph describes traditional cooling techniques?',
                'A',
                'A 段列举厚墙、遮阴庭院与穿堂风等传统做法。',
                CET6_2406_MATCH,
            ),
        ],
    },
]


class Command(BaseCommand):
    help = '导入四六级全套真题试卷（幂等）'

    def handle(self, *args, **options):
        subjects = {s.id: s for s in Subject.objects.all()}
        papers = 0
        questions = 0
        for index, item in enumerate(FULL_PAPERS):
            data = dict(item)
            questions_data = data.pop('questions')
            data['subject'] = subjects[data['subject']]
            data['order'] = index
            paper, _ = Paper.objects.update_or_create(id=data['id'], defaults=data)
            papers += 1
            for q_index, q in enumerate(questions_data):
                Question.objects.update_or_create(
                    id=q.get('id') or f"{data['id']}-q{q_index + 1:02d}",
                    defaults={
                        'paper': paper,
                        'order': q_index,
                        'section': q.get('section', ''),
                        'passage': q.get('passage', ''),
                        'stem': q['stem'],
                        'options': q['options'],
                        'answer': q['answer'],
                        'explanation': q['explanation'],
                    },
                )
                questions += 1

        # 全套真题排在各科专项卷之前
        full_ids = [p['id'] for p in FULL_PAPERS]
        others = Paper.objects.filter(subject_id__in=['cet4', 'cet6']).exclude(id__in=full_ids)
        for i, paper in enumerate(others.order_by('order', 'id')):
            paper.order = 100 + i
            paper.save(update_fields=['order'])

        # 同一科目、同一年月内按顺序编套：第 1 套、第 2 套……
        for subject in Subject.objects.all():
            buckets = {}
            for paper in subject.papers.all().order_by('year', 'month', 'order', 'id'):
                buckets.setdefault((paper.year, paper.month), []).append(paper)
            for items in buckets.values():
                for i, paper in enumerate(items):
                    if paper.set_no != i + 1:
                        paper.set_no = i + 1
                        paper.save(update_fields=['set_no'])

        self.stdout.write(f'全套试卷 {papers} 套，题目 {questions} 道')
