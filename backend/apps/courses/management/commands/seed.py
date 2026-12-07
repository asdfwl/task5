"""课程 / 词书 / 演示账号种子数据命令。

职责：导入演示账号、课程（单元/课时）与词书（词条）种子数据，全部幂等可重复执行。
关键接口/模型：Command（python manage.py seed）
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from apps.accounts.models import Profile
from apps.courses.models import Course, Lesson, Unit
from apps.vocab.models import Book, Word

COURSES = [
    {
        'slug': 'ielts-listening',
        'title': '雅思听力 · 场景精听训练',
        'badge': 'IELTS·B2–C1',
        'cover': 'c1',
        'tags': ['听力', '雅思', '场景精听'],
        'rating': 4.9,
        'desc': '不刷题海，把每一段听力真正听懂。课程覆盖租房、校园、旅行、学术讲座四大高频场景，以「盲听—精听—跟读—复述」四步法训练信息捕捉与同义替换能力。',
        'lessons_total': 48,
        'units_total': 12,
        'hours': 24,
        'learners': 2318,
        'teacher_name': '周以宁',
        'teacher_title': '前雅思听力 8.5 分 · 8 年教龄',
        'weeks': '12 周',
        'units': [
            {
                'title': 'Unit 06 · Academic Lecture',
                'lessons': [
                    {
                        'lesson_id': 'l1',
                        'title': 'Lecture 1 · 信号词与段落结构',
                        'len': '18:24',
                        'summary': '用 however / therefore / for example 等信号词，快速判断讲座的层次与转折。',
                        'audio': 'Welcome to Lecture one. Today we will focus on signpost words and how lecturers organize their ideas. Listen for however, therefore, and for example. These words tell you that the speaker is changing direction, drawing a conclusion, or giving evidence.',
                    },
                    {
                        'lesson_id': 'l2',
                        'title': 'Lecture 2 · 讲座中的举例与转折',
                        'len': '18:06',
                        'summary': '识别 for instance / on the other hand 等表达，并在笔记中用符号标出例子与转折。',
                        'audio': 'In this lecture, we will look at how examples and contrasts work in academic talks. When you hear for instance, slow down and write down the key noun. When you hear on the other hand, draw an arrow. These small habits make note taking much faster.',
                    },
                    {
                        'lesson_id': 'l3',
                        'title': '精听任务 · 填空与同义替换',
                        'len': '12 题',
                        'summary': '12 道填空覆盖数字、地址、学术名词和 6 组高频同义替换。',
                        'audio': 'Now let us practise twelve short listening tasks. You will hear a sentence twice. Write only the missing words, and check whether the speaker uses a synonym rather than the exact word in the question.',
                    },
                    {
                        'lesson_id': 'l4',
                        'title': '跟读挑战 · 3 个长难句',
                        'len': 'AI 评分',
                        'summary': '三句长难句，重点练习停顿、重音与句尾降调。',
                        'audio': 'It is not enough to understand the sentence. You need to say it with the right rhythm. Repeat after me, and pay attention to where the speaker pauses and which words carry the main stress.',
                    },
                ],
            },
        ],
    },
    {
        'slug': 'biz-speaking',
        'title': '商务口语 · 会议与表达',
        'badge': 'SPEAKING·B1–B2',
        'cover': 'c2',
        'tags': ['口语', '商务', '会议'],
        'rating': 4.8,
        'desc': '会议、汇报、谈判三大场景，开口就有 AI 反馈。',
        'lessons_total': 40,
        'units_total': 10,
        'hours': 20,
        'learners': 1864,
        'teacher_name': '林一舟',
        'teacher_title': '前外企培训总监 · 10 年商务口语教学',
        'weeks': '10 周',
        'units': [
            {
                'title': 'Unit 01 · 会议开场与观点表达',
                'lessons': [
                    {
                        'lesson_id': 'l1',
                        'title': '开场破冰 · 主持一场英文会议',
                        'len': '16:30',
                        'summary': '学习开场、介绍议程、邀请发言的地道表达。',
                        'audio': 'Good morning everyone, thank you for joining. Today we will go through three items on the agenda, and I would love to hear your thoughts on each of them.',
                    },
                    {
                        'lesson_id': 'l2',
                        'title': '表达观点 · 同意、反对与补充',
                        'len': '14:12',
                        'summary': '用 I see your point, but... 等句型礼貌地表达不同意见。',
                        'audio': 'I see your point, but I would look at it from another angle. May I add one more concern before we move on to the next topic?',
                    },
                ],
            },
        ],
    },
    {
        'slug': 'cet4-sprint',
        'title': '四级冲刺 · 12 周计划',
        'badge': 'CET-4·A2–B1',
        'cover': 'c3',
        'tags': ['四级', '冲刺', '全科'],
        'rating': 4.9,
        'desc': '五线并进，每周模考，把不确定变成确定。',
        'lessons_total': 60,
        'units_total': 15,
        'hours': 30,
        'learners': 3520,
        'teacher_name': '陈知遥',
        'teacher_title': '四级教研组长 · 带出 3000+ 过级学员',
        'weeks': '12 周',
        'units': [
            {
                'title': 'Week 01 · 核心词汇与长难句',
                'lessons': [
                    {
                        'lesson_id': 'l1',
                        'title': '高频词串讲 · 阅读必备 200 词',
                        'len': '22:05',
                        'summary': '按话题分组记忆四级阅读高频词，配套真题例句。',
                        'audio': 'Let us start with the two hundred most frequent words in CET four reading. Remember them by topic, not by alphabet.',
                    },
                    {
                        'lesson_id': 'l2',
                        'title': '长难句拆解 · 三步找到主干',
                        'len': '19:48',
                        'summary': '先找谓语，再拆从句，最后还原修饰成分。',
                        'audio': 'When you meet a long sentence, first find the verb, then cut the clauses, and finally put the modifiers back in place.',
                    },
                ],
            },
        ],
    },
]

VOCAB_BOOKS = [
    {
        'id': 'cet4', 'name': '四级核心', 'en': 'CET-4 CORE', 'tag': 'CET-4 · A2–B1', 'tone': 'teal',
        'desc': '从真题阅读与听力里筛出的高频词，先把基础盘打稳。',
        'words': [
            {'id': 'abundant', 'word': 'abundant', 'ipa': '/əˈbʌndənt/', 'pos': 'adj.', 'meaning': '丰富的；大量的', 'en': 'existing in large quantities', 'example': 'The region has abundant natural resources.', 'cn': '这个地区拥有丰富的自然资源。', 'mnemonic': 'a + bund + ant：一大群蚂蚁搬来吃不完的食物。', 'colloc': ['abundant resources', 'abundant evidence'], 'scene': 'seed', 'tone': 'olive'},
            {'id': 'approach', 'word': 'approach', 'ipa': '/əˈprəʊtʃ/', 'pos': 'n. / v.', 'meaning': '方法；接近', 'en': 'a way of dealing with something', 'example': 'We need a different approach to this problem.', 'cn': '我们需要用不同的方法解决这个问题。', 'mnemonic': 'ap-（向）+ proach（靠近）→ 走近，也是一种处理方式。', 'colloc': ['a new approach', 'approach the problem'], 'scene': 'path', 'tone': 'teal'},
            {'id': 'consequence', 'word': 'consequence', 'ipa': '/ˈkɒnsɪkwəns/', 'pos': 'n.', 'meaning': '结果；后果', 'en': 'a result or effect of an action', 'example': 'Every choice carries a consequence.', 'cn': '每个选择都伴随着后果。', 'mnemonic': 'con（一起）+ sequ（跟随）→ 跟着行动一起发生的结果。', 'colloc': ['face the consequences', 'as a consequence'], 'scene': 'ripple', 'tone': 'plum'},
            {'id': 'decline', 'word': 'decline', 'ipa': '/dɪˈklaɪn/', 'pos': 'v. / n.', 'meaning': '下降；婉拒', 'en': 'to become smaller or weaker', 'example': 'Sales declined sharply in the second quarter.', 'cn': '第二季度销售额大幅下降。', 'mnemonic': 'de（向下）+ cline（倾斜）→ 曲线往下走。', 'colloc': ['a sharp decline', 'decline an offer'], 'scene': 'arrowdown', 'tone': 'coral'},
            {'id': 'efficient', 'word': 'efficient', 'ipa': '/ɪˈfɪʃnt/', 'pos': 'adj.', 'meaning': '高效的；效率高的', 'en': 'working well without waste', 'example': 'The new workflow is far more efficient.', 'cn': '新的工作流程效率高得多。', 'mnemonic': 'ef（出）+ fic（做）+ ient → 同样时间做出更多成果。', 'colloc': ['energy efficient', 'an efficient process'], 'scene': 'target', 'tone': 'gold'},
            {'id': 'maintain', 'word': 'maintain', 'ipa': '/meɪnˈteɪn/', 'pos': 'v.', 'meaning': '维持；保养', 'en': 'to keep something at the same level', 'example': 'It takes effort to maintain a daily reading habit.', 'cn': '维持每日阅读习惯需要付出努力。', 'mnemonic': 'main（手）+ tain（握住）→ 一直握住不放。', 'colloc': ['maintain balance', 'maintain a habit'], 'scene': 'balance', 'tone': 'teal'},
            {'id': 'occur', 'word': 'occur', 'ipa': '/əˈkɜː(r)/', 'pos': 'v.', 'meaning': '发生；出现', 'en': 'to happen or take place', 'example': 'The power cut occurred late at night.', 'cn': '停电发生在深夜。', 'mnemonic': 'oc + cur（跑）→ 一件事突然跑到眼前。', 'colloc': ['occur naturally', 'it occurred to me'], 'scene': 'clock', 'tone': 'sky'},
            {'id': 'potential', 'word': 'potential', 'ipa': '/pəˈtenʃl/', 'pos': 'n. / adj.', 'meaning': '潜力；潜在的', 'en': 'the ability to develop in the future', 'example': 'She has real potential as a designer.', 'cn': '她作为设计师很有潜力。', 'mnemonic': 'potent（有力）+ ial → 还没完全爆发的能力。', 'colloc': ['great potential', 'reach your potential'], 'scene': 'seed', 'tone': 'gold'},
            {'id': 'reluctant', 'word': 'reluctant', 'ipa': '/rɪˈlʌktənt/', 'pos': 'adj.', 'meaning': '不情愿的；勉强的', 'en': 'unwilling to do something', 'example': 'He was reluctant to admit his mistake.', 'cn': '他不愿意承认自己的错误。', 'mnemonic': 're（反）+ luct（挣扎）→ 心里一直在往后拽。', 'colloc': ['reluctant to agree', 'a reluctant smile'], 'scene': 'maze', 'tone': 'sky'},
            {'id': 'significant', 'word': 'significant', 'ipa': '/sɪɡˈnɪfɪkənt/', 'pos': 'adj.', 'meaning': '重要的；显著的', 'en': 'large or important enough to notice', 'example': 'The policy made a significant difference.', 'cn': '这项政策带来了显著变化。', 'mnemonic': 'sign（标记）+ ific → 值得专门做个标记的。', 'colloc': ['a significant change', 'statistically significant'], 'scene': 'ripple', 'tone': 'ink'},
            {'id': 'occupy', 'word': 'occupy', 'ipa': '/ˈɒkjupaɪ/', 'pos': 'v.', 'meaning': '占据；占用', 'en': 'to fill or use a space', 'example': 'Boxes occupy most of the storage room.', 'cn': '箱子占据了大部分储藏室。', 'mnemonic': 'oc + cupy（拿）→ 把空间一把拿满。', 'colloc': ['occupy space', 'occupy a position'], 'scene': 'layers', 'tone': 'olive'},
            {'id': 'release', 'word': 'release', 'ipa': '/rɪˈliːs/', 'pos': 'v. / n.', 'meaning': '释放；发布', 'en': 'to let something go or make it public', 'example': 'The studio will release the film next spring.', 'cn': '制片厂将在明年春天发行这部电影。', 'mnemonic': 're（回）+ lease（松开）→ 松开手，让它出去。', 'colloc': ['release a report', 'release pressure'], 'scene': 'spring', 'tone': 'coral'},
        ],
    },
    {
        'id': 'ielts', 'name': '雅思高频', 'en': 'IELTS ESSENTIAL', 'tag': 'IELTS · B2–C1', 'tone': 'coral',
        'desc': '学术阅读、听力与写作里的高频替换词，按话题成组记忆。',
        'words': [
            {'id': 'resilient', 'word': 'resilient', 'ipa': '/rɪˈzɪliənt/', 'pos': 'adj.', 'meaning': '有韧性的；能迅速恢复的', 'en': 'able to recover quickly', 'example': 'The team stayed resilient despite the setback.', 'cn': '尽管遭遇挫折，团队依然保持了韧性。', 'mnemonic': 're（回）+ sil（跳）+ ient → 被压弯也能弹回来。', 'colloc': ['a resilient economy', 'emotionally resilient'], 'scene': 'spring', 'tone': 'teal'},
            {'id': 'advocate', 'word': 'advocate', 'ipa': '/ˈædvəkeɪt/', 'pos': 'v. / n.', 'meaning': '提倡；拥护者', 'en': 'to publicly support an idea', 'example': 'Many educators advocate learning through real tasks.', 'cn': '许多教育者提倡通过真实任务来学习。', 'mnemonic': 'ad（向）+ voc（喊）+ ate → 向着人群发声。', 'colloc': ['advocate change', 'a strong advocate'], 'scene': 'speech', 'tone': 'coral'},
            {'id': 'sustainable', 'word': 'sustainable', 'ipa': '/səˈsteɪnəbl/', 'pos': 'adj.', 'meaning': '可持续的；能长期维持的', 'en': 'able to continue over time', 'example': 'Small daily habits are more sustainable than bursts of effort.', 'cn': '每天的小习惯比一时的猛攻更可持续。', 'mnemonic': 'sus（在下）+ tain（握住）→ 能从下面一直托住。', 'colloc': ['sustainable growth', 'environmentally sustainable'], 'scene': 'cycle', 'tone': 'olive'},
            {'id': 'criterion', 'word': 'criterion', 'ipa': '/kraɪˈtɪəriən/', 'pos': 'n.', 'meaning': '标准；准则', 'en': 'a standard for judging something', 'example': 'Fluency is only one criterion for a good speaker.', 'cn': '流利度只是衡量优秀表达者的标准之一。', 'mnemonic': 'crit（判断）+ erion → 用来判断的那把尺子。', 'colloc': ['meet the criteria', 'a key criterion'], 'scene': 'check', 'tone': 'gold'},
            {'id': 'phenomenon', 'word': 'phenomenon', 'ipa': '/fəˈnɒmɪnən/', 'pos': 'n.', 'meaning': '现象；非凡的事物', 'en': 'a fact or event that can be observed', 'example': 'The phenomenon is common among adult learners.', 'cn': '这一现象在成人学习者中很常见。', 'mnemonic': 'phen（显现）+ omenon → 出现在眼前的事情。', 'colloc': ['a natural phenomenon', 'a global phenomenon'], 'scene': 'ripple', 'tone': 'plum'},
            {'id': 'coherent', 'word': 'coherent', 'ipa': '/kəʊˈhɪərənt/', 'pos': 'adj.', 'meaning': '连贯的；有条理的', 'en': 'logical and easy to follow', 'example': 'A coherent essay needs a clear line of argument.', 'cn': '一篇连贯的文章需要清晰的论证主线。', 'mnemonic': 'co（一起）+ her（粘）+ ent → 句子彼此粘在一起。', 'colloc': ['a coherent argument', 'coherent writing'], 'scene': 'bridge', 'tone': 'teal'},
            {'id': 'comprehensive', 'word': 'comprehensive', 'ipa': '/ˌkɒmprɪˈhensɪv/', 'pos': 'adj.', 'meaning': '全面的；综合的', 'en': 'including all the necessary details', 'example': 'The report offers a comprehensive review of the data.', 'cn': '这份报告对数据进行了全面回顾。', 'mnemonic': 'com（全部）+ prehend（抓住）→ 把所有部分都抓住。', 'colloc': ['a comprehensive review', 'comprehensive coverage'], 'scene': 'layers', 'tone': 'ink'},
            {'id': 'ambiguous', 'word': 'ambiguous', 'ipa': '/æmˈbɪɡjuəs/', 'pos': 'adj.', 'meaning': '模棱两可的；含糊的', 'en': 'open to more than one meaning', 'example': 'The instructions were deliberately ambiguous.', 'cn': '这些说明故意写得模棱两可。', 'mnemonic': 'ambi（两边）+ guous → 两边都说得通，所以不确定。', 'colloc': ['an ambiguous answer', 'deliberately ambiguous'], 'scene': 'maze', 'tone': 'sky'},
            {'id': 'deteriorate', 'word': 'deteriorate', 'ipa': '/dɪˈtɪəriəreɪt/', 'pos': 'v.', 'meaning': '恶化；退化', 'en': 'to become worse over time', 'example': 'Air quality deteriorated over the winter.', 'cn': '冬季空气质量恶化了。', 'mnemonic': 'deterior（更坏）+ ate → 状态一天天往下掉。', 'colloc': ['health deteriorated', 'deteriorating conditions'], 'scene': 'arrowdown', 'tone': 'coral'},
            {'id': 'inevitable', 'word': 'inevitable', 'ipa': '/ɪnˈevɪtəbl/', 'pos': 'adj.', 'meaning': '不可避免的', 'en': 'certain to happen', 'example': 'Some degree of change is inevitable.', 'cn': '某种程度的变化是不可避免的。', 'mnemonic': 'in（不）+ evit（避开）+ able → 躲不开的。', 'colloc': ['an inevitable result', 'it is inevitable that'], 'scene': 'clock', 'tone': 'plum'},
            {'id': 'mitigate', 'word': 'mitigate', 'ipa': '/ˈmɪtɪɡeɪt/', 'pos': 'v.', 'meaning': '缓解；减轻', 'en': 'to make something less serious', 'example': 'Trees can mitigate the effects of urban heat.', 'cn': '树木可以缓解城市热岛效应。', 'mnemonic': 'mit（轻）+ igate → 把沉重的事情变轻一点。', 'colloc': ['mitigate the risk', 'mitigate the impact'], 'scene': 'shield', 'tone': 'olive'},
            {'id': 'perceive', 'word': 'perceive', 'ipa': '/pəˈsiːv/', 'pos': 'v.', 'meaning': '察觉；理解', 'en': 'to notice or understand something', 'example': 'People perceive silence in different ways.', 'cn': '人们对沉默有不同的感受。', 'mnemonic': 'per（完全）+ ceive（拿）→ 完全接收到一个信号。', 'colloc': ['perceive a change', 'be perceived as'], 'scene': 'compass', 'tone': 'gold'},
        ],
    },
    {
        'id': 'daily', 'name': '日常口语', 'en': 'DAILY CONVERSATION', 'tag': 'LIFE · A2–B2', 'tone': 'gold',
        'desc': '点餐、通勤、约见、购物，生活里马上就能用上的表达。',
        'words': [
            {'id': 'bargain', 'word': 'bargain', 'ipa': '/ˈbɑːɡən/', 'pos': 'n. / v.', 'meaning': '便宜货；讨价还价', 'en': 'something bought for less than its usual price', 'example': 'I got this jacket at a bargain.', 'cn': '我用很便宜的价格买到了这件夹克。', 'mnemonic': 'bar（酒吧）+ gain（得到）→ 在酒吧淘到便宜货。', 'colloc': ['a real bargain', 'bargain with someone'], 'scene': 'tag', 'tone': 'gold'},
            {'id': 'commute', 'word': 'commute', 'ipa': '/kəˈmjuːt/', 'pos': 'v. / n.', 'meaning': '通勤；往返', 'en': 'to travel regularly between home and work', 'example': 'I commute by subway every morning.', 'cn': '我每天早晨乘地铁通勤。', 'mnemonic': 'com（共同）+ mute（改变）→ 每天在两地之间切换。', 'colloc': ['a long commute', 'commute to work'], 'scene': 'path', 'tone': 'teal'},
            {'id': 'crave', 'word': 'crave', 'ipa': '/kreɪv/', 'pos': 'v.', 'meaning': '渴望；很想', 'en': 'to want something very strongly', 'example': 'I crave a cup of coffee after lunch.', 'cn': '午饭后我很想喝杯咖啡。', 'mnemonic': 'c + rave（狂热）→ 想到有点上头。', 'colloc': ['crave attention', 'crave a snack'], 'scene': 'seed', 'tone': 'coral'},
            {'id': 'errand', 'word': 'errand', 'ipa': '/ˈerənd/', 'pos': 'n.', 'meaning': '差事；跑腿', 'en': 'a small task that needs to be done', 'example': 'I have a few errands to run downtown.', 'cn': '我要去市中心办几件小事。', 'mnemonic': 'err（走）+ and → 跑出去办的一件件小事。', 'colloc': ['run errands', 'a quick errand'], 'scene': 'check', 'tone': 'sky'},
            {'id': 'gather', 'word': 'gather', 'ipa': '/ˈɡæðə(r)/', 'pos': 'v.', 'meaning': '聚集；收集', 'en': 'to come together in one place', 'example': 'We gathered around the table to eat.', 'cn': '我们围坐在桌旁吃饭。', 'mnemonic': '把散落的人和东西，一点点收到同一个圆心。', 'colloc': ['gather information', 'gather around'], 'scene': 'gather', 'tone': 'olive'},
            {'id': 'hesitate', 'word': 'hesitate', 'ipa': '/ˈhezɪteɪt/', 'pos': 'v.', 'meaning': '犹豫；迟疑', 'en': 'to pause before doing something', 'example': "Don't hesitate to ask if you need help.", 'cn': '需要帮助时尽管问。', 'mnemonic': 'hes（粘住）+ itate → 脚被粘住，迈不出去。', 'colloc': ['hesitate to ask', 'without hesitation'], 'scene': 'maze', 'tone': 'plum'},
            {'id': 'itinerary', 'word': 'itinerary', 'ipa': '/aɪˈtɪnərəri/', 'pos': 'n.', 'meaning': '行程；旅行计划', 'en': 'a plan for a journey', 'example': 'Our itinerary includes three cities in five days.', 'cn': '我们的行程是五天内游览三座城市。', 'mnemonic': 'itiner（旅程）+ ary → 一整个旅程的清单。', 'colloc': ['a travel itinerary', 'plan an itinerary'], 'scene': 'path', 'tone': 'gold'},
            {'id': 'leftovers', 'word': 'leftovers', 'ipa': '/ˈleftəʊvəz/', 'pos': 'n.', 'meaning': '剩菜；剩余物', 'en': 'food remaining after a meal', 'example': 'We had leftovers for dinner last night.', 'cn': '我们昨晚把剩菜当晚饭吃了。', 'mnemonic': 'left（剩下）+ overs → 留下来的那些东西。', 'colloc': ['eat leftovers', 'leftover food'], 'scene': 'cycle', 'tone': 'olive'},
            {'id': 'nearby', 'word': 'nearby', 'ipa': '/ˌnɪəˈbaɪ/', 'pos': 'adj. / adv.', 'meaning': '附近的；在附近', 'en': 'not far away', 'example': 'There is a pharmacy nearby.', 'cn': '附近有一家药店。', 'mnemonic': 'near（近）+ by（在旁边）→ 就在旁边不远。', 'colloc': ['a nearby café', 'live nearby'], 'scene': 'compass', 'tone': 'teal'},
            {'id': 'schedule', 'word': 'schedule', 'ipa': '/ˈʃedjuːl/', 'pos': 'n. / v.', 'meaning': '日程；安排', 'en': 'a plan of times and activities', 'example': 'My schedule is packed this week.', 'cn': '我这周日程排得很满。', 'mnemonic': 'sched（纸片）+ ule → 写在小纸片上的时间安排。', 'colloc': ['a busy schedule', 'schedule a meeting'], 'scene': 'calendar', 'tone': 'coral'},
            {'id': 'split', 'word': 'split', 'ipa': '/splɪt/', 'pos': 'v.', 'meaning': '分摊；分开', 'en': 'to divide something into parts', 'example': "Let's split the bill evenly.", 'cn': '我们平摊账单吧。', 'mnemonic': 's + plit（劈开）→ 一分为二。', 'colloc': ['split the bill', 'split into groups'], 'scene': 'balance', 'tone': 'sky'},
            {'id': 'upgrade', 'word': 'upgrade', 'ipa': '/ˌʌpˈɡreɪd/', 'pos': 'v. / n.', 'meaning': '升级；提升', 'en': 'to improve to a higher level', 'example': 'I upgraded my phone last month.', 'cn': '我上个月升级了手机。', 'mnemonic': 'up（向上）+ grade（等级）→ 往更高的等级走。', 'colloc': ['upgrade a plan', 'an upgrade to the system'], 'scene': 'spring', 'tone': 'ink'},
        ],
    },
]

USERS = [
    {'account': 'demo', 'password': 'demo1234', 'name': '演示学员', 'role': 'student', 'staff': False},
    {'account': 'admin', 'password': 'admin1234', 'name': '管理员', 'role': 'admin', 'staff': True},
]


class Command(BaseCommand):
    help = '导入课程、词书与演示账号种子数据（幂等）'

    def handle(self, *args, **options):
        self.seed_users()
        self.seed_courses()
        self.seed_vocab()
        self.stdout.write(self.style.SUCCESS('种子数据导入完成'))

    def seed_users(self):
        """创建/更新演示账号（demo 学员、admin 管理员）及资料。"""
        for data in USERS:
            user = User.objects.filter(username__iexact=data['account']).first()
            if user is None:
                user = User(username=data['account'])
            user.set_password(data['password'])
            user.is_staff = data['staff']
            user.is_superuser = data['staff']
            user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={'name': data['name'], 'role': data['role']},
            )
        self.stdout.write('用户种子完成')

    def seed_courses(self):
        """创建/更新课程、单元与课时。"""
        for cdata in COURSES:
            units_data = cdata.pop('units')
            course, _ = Course.objects.update_or_create(
                slug=cdata['slug'], defaults=cdata,
            )
            cdata['units'] = units_data
            for u_idx, udata in enumerate(units_data):
                unit, _ = Unit.objects.update_or_create(
                    course=course, title=udata['title'],
                    defaults={'order': u_idx},
                )
                for l_idx, ldata in enumerate(udata['lessons']):
                    Lesson.objects.update_or_create(
                        unit=unit, lesson_id=ldata['lesson_id'],
                        defaults={
                            'title': ldata['title'],
                            'len': ldata['len'],
                            'summary': ldata['summary'],
                            'audio': ldata['audio'],
                            'order': l_idx,
                        },
                    )
        self.stdout.write(f'课程种子完成: {Course.objects.count()} 门')

    def seed_vocab(self):
        """创建/更新词书与词条。"""
        for b_idx, bdata in enumerate(VOCAB_BOOKS):
            words_data = bdata.pop('words')
            book, _ = Book.objects.update_or_create(
                id=bdata['id'],
                defaults={
                    'name': bdata['name'], 'en': bdata['en'], 'tag': bdata['tag'],
                    'tone': bdata['tone'], 'desc': bdata['desc'], 'order': b_idx,
                },
            )
            bdata['words'] = words_data
            for wdata in words_data:
                Word.objects.update_or_create(
                    id=wdata['id'],
                    defaults={
                        'book': book, 'word': wdata['word'], 'ipa': wdata['ipa'],
                        'pos': wdata['pos'], 'meaning': wdata['meaning'], 'en': wdata['en'],
                        'example': wdata['example'], 'cn': wdata['cn'],
                        'mnemonic': wdata['mnemonic'], 'colloc': wdata['colloc'],
                        'scene': wdata['scene'], 'tone': wdata['tone'],
                    },
                )
        self.stdout.write(f'词书种子完成: {Book.objects.count()} 本 / {Word.objects.count()} 词')
