"""学习报告业务逻辑。

职责：汇总词汇/课程/口语数据，计算六维能力雷达、薄弱项、热力图与周/月趋势，
并根据薄弱项一键生成下周学习计划（投递 MQ 通知）。
关键接口/模型：build_report(user, period)、generate_next_plan(user)
"""
from datetime import timedelta

from django.utils import timezone

from apps.courses.models import Course, Enrollment
from apps.dashboard.models import PlanTask
from apps.mq.services import enqueue
from apps.speaking.models import Attempt
from apps.vocab.models import DayRecord, VocabState, Word, WordProgress

WEEK_LABELS = ['一', '二', '三', '四', '五', '六', '日']

DIMENSION_LABELS = {
    'listening': '听力',
    'speaking': '口语',
    'vocabulary': '词汇',
    'reading': '阅读',
    'writing': '写作',
    'exam': '综合',
}

WEAK_TEXT = {
    'listening': (
        '课程进度偏慢，听力输入的连续天数不足',
        '每天完成 1 节精听课，并连续打卡 7 天',
    ),
    'speaking': (
        '口语练习次数偏少，流利度提升受限',
        '每天完成 2 组跟读，优先练长句停顿',
    ),
    'vocabulary': (
        '已学词占比不高，词汇基础还不稳固',
        '每天用 15 分钟复习到期的单词',
    ),
    'reading': (
        '词汇与课程进度不够均衡，精读输入偏少',
        '每天精读 1 段外刊并复述三句话',
    ),
    'writing': (
        '课程推进不足，写作输出练习偏少',
        '每周完成 2 篇写作提纲，先列分论点再动笔',
    ),
    'exam': (
        '综合维度偏弱，各模块发展不均衡',
        '每周做 1 次限时模考，按弱项分配复习时间',
    ),
}


def clamp(value):
    return max(0, min(100, round(value)))


def streak_days(user, today):
    dates = set(
        DayRecord.objects.filter(user=user, date__gte=today - timedelta(days=60))
        .values_list('date', flat=True)
    )
    streak = 0
    cursor = today
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def average_course_progress(user):
    enrollments = list(Enrollment.objects.filter(user=user).select_related('course'))
    if not enrollments:
        return 0.0
    return sum(e.progress() for e in enrollments) / len(enrollments)


def build_week(records, start, end, period):
    if period == 'week':
        result = []
        for offset in range(6, -1, -1):
            day = end - timedelta(days=offset)
            record = records.get(day)
            result.append({
                'label': WEEK_LABELS[day.weekday()],
                'minutes': (record.seconds // 60) if record else 0,
                'words': (record.learned + record.reviewed) if record else 0,
            })
        return result

    result = []
    chunk_index = 0
    cursor = start
    while cursor <= end:
        days = [
            cursor + timedelta(days=offset)
            for offset in range(7)
            if cursor + timedelta(days=offset) <= end
        ]
        chunk_records = [records[d] for d in days if d in records]
        result.append({
            'label': f'第{chunk_index + 1}周',
            'minutes': sum(r.seconds for r in chunk_records) // 60,
            'words': sum(r.learned + r.reviewed for r in chunk_records),
        })
        chunk_index += 1
        cursor += timedelta(days=7)
    return result


def build_heatmap(records, today):
    items = []
    for offset in range(27, -1, -1):
        day = today - timedelta(days=offset)
        record = records.get(day)
        minutes = (record.seconds // 60) if record else 0
        if minutes <= 0:
            level = 0
        elif minutes <= 15:
            level = 1
        elif minutes <= 35:
            level = 2
        elif minutes <= 60:
            level = 3
        else:
            level = 4
        items.append({'date': day.isoformat(), 'level': level, 'minutes': minutes})
    return items


def build_dimensions(user, today, accuracy):
    progress = average_course_progress(user)
    streak = streak_days(user, today)

    learned_words = WordProgress.objects.filter(user=user).exclude(status='new').count()
    total_words = Word.objects.count()
    learned_ratio = (learned_words / total_words * 100) if total_words else 0

    all_scores = list(Attempt.objects.filter(user=user).values_list('score', flat=True))
    # 口语没有数据时给 40 分基数，避免新用户该维度直接归零。
    speaking = clamp(sum(all_scores) / len(all_scores)) if all_scores else 40

    listening = clamp(progress * 0.7 + min(streak, 7) / 7 * 30)
    vocabulary = clamp(learned_ratio * 0.6 + accuracy * 0.4)
    reading = clamp(learned_ratio * 0.5 + progress * 0.5)
    writing = clamp(progress * 0.6)
    exam = clamp((listening + speaking + vocabulary + reading + writing) / 5)

    scores = {
        'listening': listening,
        'speaking': speaking,
        'vocabulary': vocabulary,
        'reading': reading,
        'writing': writing,
        'exam': exam,
    }
    return [
        {'key': key, 'label': DIMENSION_LABELS[key], 'score': scores[key]}
        for key in DIMENSION_LABELS
    ]


VOCAB_GOAL_BY_KEYWORD = [
    ('零基础', 1500), ('入门', 1500), ('中考', 1600), ('高考', 3500),
    ('四级', 4500), ('六级', 6000), ('考研', 5500),
    ('雅思', 8000), ('托福', 9000), ('学术', 10000),
]
VOCAB_GOAL_BY_LEVEL = {'A1': 1500, 'A2': 3500, 'B1': 5000, 'B2': 8000, 'C1': 12000, 'C2': 16000}


def vocab_goal(user):
    """目标词汇量：优先按学习目标关键词匹配，否则按当前 CEFR 等级的下一档估算。"""
    profile = user.profile
    target = profile.target or ''
    for key, goal in VOCAB_GOAL_BY_KEYWORD:
        if key in target:
            return goal
    return VOCAB_GOAL_BY_LEVEL.get(profile.level, 4500)


def build_report(user, period):
    """生成学习报告（period=week 近 7 天 / month 近 30 天），返回汇总、趋势、维度与薄弱项。"""
    today = timezone.localdate()
    days = 7 if period == 'week' else 30
    start = today - timedelta(days=days - 1)
    end = today

    fetch_start = min(start, today - timedelta(days=27))
    records = {
        r.date: r
        for r in DayRecord.objects.filter(user=user, date__gte=fetch_start, date__lte=end)
    }
    range_records = [r for day, r in records.items() if start <= day <= end]

    answered = sum(r.answered for r in range_records)
    correct = sum(r.correct for r in range_records)
    accuracy = round(correct / answered * 100) if answered else 0

    attempt_scores = list(
        Attempt.objects.filter(
            user=user, created_at__date__gte=start, created_at__date__lte=end,
        ).values_list('score', flat=True)
    )

    # 简化：Enrollment 只保存 completed_lessons 列表，没有逐课时完成时间戳，
    # 无法按区间过滤，因此直接使用该用户所有报名课程的已完成课时总数。
    lessons_completed = sum(
        len(e.completed_lessons) for e in Enrollment.objects.filter(user=user)
    )

    state = VocabState.objects.filter(user=user).first()

    summary = {
        'minutes': sum(r.seconds for r in range_records) // 60,
        'wordsLearned': sum(r.learned for r in range_records),
        'wordsReviewed': sum(r.reviewed for r in range_records),
        'accuracy': accuracy,
        'lessonsCompleted': lessons_completed,
        'speakingAttempts': len(attempt_scores),
        'speakingAvg': round(sum(attempt_scores) / len(attempt_scores)) if attempt_scores else 0,
        'xp': state.xp if state else 0,
    }

    dimensions = build_dimensions(user, today, accuracy)
    weak_points = []
    for item in sorted(dimensions, key=lambda d: d['score'])[:3]:
        why, action = WEAK_TEXT[item['key']]
        weak_points.append({
            'title': item['label'],
            'why': why,
            'action': action,
            'score': item['score'],
        })

    enrollments = list(Enrollment.objects.filter(user=user).select_related('course'))
    if enrollments:
        courses = [
            {'slug': e.course.slug, 'title': e.course.title, 'progress': e.progress()}
            for e in enrollments
        ]
    else:
        courses = [
            {'slug': c.slug, 'title': c.title, 'progress': 0}
            for c in Course.objects.all().order_by('id')
        ]

    learned_words = WordProgress.objects.filter(user=user).exclude(status='new').count()
    all_scores = list(Attempt.objects.filter(user=user).values_list('score', flat=True))

    return {
        'period': period,
        'startDate': start.isoformat(),
        'endDate': end.isoformat(),
        'summary': summary,
        'week': build_week(records, start, end, period),
        'heatmap': build_heatmap(records, today),
        'dimensions': dimensions,
        'weakPoints': weak_points,
        'courses': courses,
        'vocab': {'learned': learned_words, 'total': Word.objects.count(), 'goal': vocab_goal(user)},
        'speaking': {
            'attempts': len(all_scores),
            'avgScore': round(sum(all_scores) / len(all_scores)) if all_scores else 0,
        },
    }


def generate_next_plan(user):
    """根据周报薄弱项生成下周计划任务（同名任务去重），返回新建任务与薄弱项。"""
    report = build_report(user, 'week')
    weak_points = report['weakPoints']

    # PlanTask 没有 created_at 字段，无法按「当天」精确去重，
    # 这里以该用户是否已存在同名任务作为去重条件。
    existing_titles = set(
        PlanTask.objects.filter(user=user).values_list('title', flat=True)
    )
    order = PlanTask.objects.filter(user=user).count()

    created = []
    for item in weak_points:
        if item['action'] in existing_titles:
            continue
        task = PlanTask.objects.create(
            user=user,
            title=item['action'],
            meta='预计 15 分钟 · 来自学习报告',
            order=order,
        )
        order += 1
        existing_titles.add(item['action'])
        created.append({
            'id': task.pk,
            'title': task.title,
            'meta': task.meta,
            'done': task.done,
        })

    enqueue('report.plan_generated', {'userId': user.pk, 'count': len(created)})
    return created, weak_points
