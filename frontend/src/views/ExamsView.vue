<!--
  文件：ExamsView.vue
  职责：真题练习页，包含科目列表、试卷筛选与列表、在线答题（答题卡+草稿）、答案解析、历史成绩、成绩结算
  路由：/app/exams
  关键区块：科目列表、试卷目录（筛选侧栏+试卷卡片）、答案解析、历史成绩、答题页、成绩结果与逐题解析
-->
<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { get, post } from '../api/client'
import Icon from '../components/Icon.vue'

// ---- 常量：序号/考试名称映射 ----
const ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI']
const CN_NUM = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十']
const EXAM_CN = { 'CET-4': '四级', 'CET-6': '六级', IELTS: '雅思', TOEFL: '托福' }
const LEVEL_CN = { 'CET-4': '四级', 'CET-6': '六级', 'CET-4/6': '四六级', IELTS: '雅思', TOEFL: '托福' }

const subjects = ref([])
const loading = ref(true)
const error = ref('')
const pageError = ref('')

// ---- 视图状态（subjects / subject / answers / history / exam / result） ----
const view = ref('subjects')
const category = ref('大学考试')
const subject = ref(null)
const paper = ref(null)
const answers = reactive({})
const result = ref(null)
const answerSheet = ref(null)
const submitting = ref(false)
const history = ref([])
const tipVisible = ref(true)
const draftTip = ref(false)

// ---- 试卷筛选条件 ----
const filterYear = ref('全部')
const filterMonth = ref('全部')
const filterSet = ref('全部')
const filterType = ref('全部')
const filterLevel = ref('全部')

const categories = computed(() => [...new Set(subjects.value.map((s) => s.category))])
const visibleSubjects = computed(() => subjects.value.filter((s) => s.category === category.value))
const total = computed(() => paper.value?.questions.length || 0)
const answeredCount = computed(() => (paper.value ? paper.value.questions.filter((q) => answers[q.id]).length : 0))

/* ---------- 试卷列表与筛选（真题筛选：题型/等级/套数/月份/年份） ---------- */
const papers = computed(() => subject.value?.papers || [])

function levelOf(item) {
  return LEVEL_CN[item.exam] || item.exam
}

const typeOptions = ['听力', '选词填空', '段落匹配', '阅读理解', '写作', '翻译']
const levelOptions = computed(() => [...new Set(papers.value.map(levelOf))])
const YEAR_COUNT = 12
const yearOptions = computed(() => {
  const years = new Set()
  const currentYear = new Date().getFullYear()
  for (let y = currentYear; y > currentYear - YEAR_COUNT; y -= 1) years.add(y)
  papers.value.forEach((p) => years.add(p.year))
  return [...years].sort((a, b) => b - a)
})
const monthOptions = computed(() => [...new Set(papers.value.map((p) => p.month))].sort((a, b) => a - b))
const setOptions = computed(() => {
  const scoped = papers.value.filter(
    (p) => (filterYear.value === '全部' || p.year === filterYear.value)
      && (filterMonth.value === '全部' || p.month === filterMonth.value)
      && (filterType.value === '全部' || p.section === filterType.value)
      && (filterLevel.value === '全部' || levelOf(p) === filterLevel.value),
  )
  return [...new Set(scoped.map((p) => p.setNo))].sort((a, b) => a - b)
})

const filteredPapers = computed(() => papers.value.filter((p) => {
  if (filterYear.value !== '全部' && p.year !== filterYear.value) return false
  if (filterMonth.value !== '全部' && p.month !== filterMonth.value) return false
  if (filterSet.value !== '全部' && p.setNo !== filterSet.value) return false
  if (filterType.value !== '全部' && p.section !== filterType.value) return false
  if (filterLevel.value !== '全部' && levelOf(p) !== filterLevel.value) return false
  return true
}))

/* ---------- 试卷结构（按题型分组，用于答题页） ---------- */
const groups = computed(() => {
  const list = paper.value?.questions || []
  const map = new Map()
  list.forEach((q, i) => {
    const key = q.section || '试题'
    if (!map.has(key)) map.set(key, { section: key, questions: [] })
    map.get(key).questions.push({ ...q, no: i + 1 })
  })
  return [...map.values()].map((g, i) => ({
    ...g,
    letter: String.fromCharCode(65 + i),
    roman: ROMAN[i] || i + 1,
    blocks: blocksOf(g.questions),
  }))
})

function blocksOf(questions) {
  const out = []
  questions.forEach((q) => {
    const last = out[out.length - 1]
    if (last && last.passage === (q.passage || '')) last.questions.push(q)
    else out.push({ passage: q.passage || '', questions: [q] })
  })
  return out
}

function partScore() {
  const exam = paper.value?.exam || ''
  return exam.startsWith('CET') ? '248.5分' : '—'
}

function paperTitle(item) {
  if (!item) return ''
  const name = EXAM_CN[item.exam] || item.exam
  if (item.section === '全套真题') return `${item.year}年${item.month}月${name}真题第${item.setNo}套`
  return item.title
}

function setLabel(no) {
  return `第${CN_NUM[no - 1] || no}套`
}

function daysLeft(dateStr) {
  if (!dateStr) return null
  const target = new Date(`${dateStr}T00:00:00`)
  return Math.ceil((target - new Date()) / 86400000)
}

function badgeText(item) {
  const days = daysLeft(item.examDate)
  if (days !== null && days >= 0) return `${item.badge} · 距考 ${days} 天`
  return item.badge
}

/* ---------- 数据加载 ---------- */
async function load() {
  loading.value = true
  error.value = ''
  try {
    subjects.value = await get('/exams/subjects')
    if (!categories.value.includes(category.value) && categories.value.length) {
      category.value = categories.value[0]
    }
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)

async function openSubject(item) {
  pageError.value = ''
  try {
    subject.value = await get(`/exams/subjects/${item.id}`)
    resetFilters()
    view.value = 'subject'
  } catch (e) {
    pageError.value = e.message
  }
}

async function openHistory(item) {
  pageError.value = ''
  try {
    history.value = await get(`/exams/records?subject=${item.id}`)
    subject.value = item
    view.value = 'history'
  } catch (e) {
    pageError.value = e.message
  }
}

function resetFilters() {
  filterType.value = '全部'
  filterLevel.value = '全部'
  filterYear.value = '全部'
  filterMonth.value = '全部'
  filterSet.value = '全部'
}

function pickFilter(kind, value) {
  if (kind === 'set') {
    filterSet.value = value
    return
  }
  if (kind === 'type') filterType.value = value
  if (kind === 'level') filterLevel.value = value
  if (kind === 'year') filterYear.value = value
  if (kind === 'month') filterMonth.value = value
  filterSet.value = '全部'
}

async function startPaper(item) {
  pageError.value = ''
  try {
    const detail = await get(`/exams/papers/${item.id}`)
    Object.keys(answers).forEach((key) => delete answers[key])
    const draft = readDraft(item.id)
    Object.assign(answers, draft)
    paper.value = detail
    result.value = null
    tipVisible.value = true
    view.value = 'exam'
  } catch (e) {
    pageError.value = e.message
  }
}

async function openAnswers(item) {
  pageError.value = ''
  try {
    answerSheet.value = await get(`/exams/papers/${item.id}/answers`)
    view.value = 'answers'
  } catch (e) {
    pageError.value = e.message
  }
}

// ---- 答题：选择 / 跳转 / 草稿 ----
function optionKey(opt, i) {
  return opt.key || String.fromCharCode(65 + i)
}

function pick(question, key) {
  if (result.value) return
  answers[question.id] = key
}

function jumpTo(id) {
  const el = document.getElementById(`exq-${id}`)
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' })
}

function draftKey(id) {
  return `exam-draft:${id}`
}

function readDraft(id) {
  try {
    return JSON.parse(localStorage.getItem(draftKey(id)) || '{}') || {}
  } catch {
    return {}
  }
}

function saveDraft() {
  if (!paper.value) return
  localStorage.setItem(draftKey(paper.value.id), JSON.stringify({ ...answers }))
  draftTip.value = true
  setTimeout(() => { draftTip.value = false }, 2000)
}

function detailOf(questionId) {
  return result.value?.detail.find((item) => item.id === questionId) || null
}

// ---- 交卷判分 ----
async function submit() {
  if (!paper.value || submitting.value) return
  pageError.value = ''
  submitting.value = true
  try {
    result.value = await post(`/exams/papers/${paper.value.id}/submit`, { answers: { ...answers } })
    localStorage.removeItem(draftKey(paper.value.id))
    view.value = 'result'
    await load()
  } catch (e) {
    pageError.value = e.message
  } finally {
    submitting.value = false
  }
}

// ---- 视图返回与工具函数 ----
async function backToSubject() {
  view.value = 'subject'
  result.value = null
  answerSheet.value = null
  paper.value = null
  try {
    subject.value = await get(`/exams/subjects/${subject.value.id}`)
  } catch (e) {
    pageError.value = e.message
  }
}

function backToSubjects() {
  view.value = 'subjects'
  subject.value = null
  paper.value = null
  result.value = null
  answerSheet.value = null
}

function formatTime(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}
</script>

<template>
  <section class="view exams-view">
    <div v-if="pageError" class="form-alert">{{ pageError }}</div>

    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b>
      <p>{{ error }}</p>
    </div>

    <template v-else>
      <!-- ===== 科目列表 ===== -->
      <div v-if="view === 'subjects'">
        <div class="page-head">
          <div>
            <h1>真题练习</h1>
            <div class="sub">四级 · 六级 · 雅思 · 托福，整套真题与专项题型</div>
          </div>
          <div class="head-actions">
            <span class="pill"><Icon name="target" size="sm" /> 全部 {{ subjects.length }} 个科目</span>
          </div>
        </div>
        <div class="ex-hint">根据你的需求选择合适的科目开始练习</div>

        <div class="ex-tabs">
          <button
            v-for="c in categories" :key="c" class="ex-tab" type="button"
            :class="{ active: c === category }" @click="category = c"
          >
            {{ c }}
          </button>
        </div>

        <div class="ex-grid">
          <article v-for="s in visibleSubjects" :key="s.id" class="ex-subject">
            <span class="ex-badge">{{ badgeText(s) }}</span>
            <h3>{{ s.name }}</h3>
            <p class="ex-sub-desc">{{ s.desc }}</p>
            <div class="ex-sub-meta">{{ s.paperCount }} 套试卷 · {{ s.questionCount }} 道题</div>
            <div class="ex-sub-foot">
              <button class="ex-btn ex-btn-line" type="button" @click="openHistory(s)">
                <Icon name="chart" size="sm" /> 历史成绩
              </button>
              <button class="ex-btn ex-btn-dark" type="button" @click="openSubject(s)">
                <Icon name="play" size="sm" /> 进入
              </button>
            </div>
          </article>
        </div>
      </div>

      <!-- ===== 试卷目录：左侧筛选条件 + 右侧试卷卡片 ===== -->
      <div v-else-if="view === 'subject' && subject" class="ex-catalog">
        <div class="ex-catalog-head">
          <button class="ex-back" type="button" @click="backToSubjects">
            <Icon name="chevron" size="sm" /> 全部科目
          </button>
          <div class="ex-catalog-title">
            <h2>{{ subject.name }}</h2>
            <button class="ex-btn ex-btn-line ex-btn-xs" type="button" @click="openHistory(subject)">
              <Icon name="chart" size="sm" /> 历史成绩
            </button>
          </div>
        </div>

        <aside class="ex-filter">
          <div class="ex-filter-head">
            <Icon name="list" size="sm" /> 筛选条件
          </div>

          <div v-if="typeOptions.length > 1" class="ex-filter-group">
            <div class="ex-filter-label"><Icon name="book" size="sm" /> 题型选择</div>
            <div class="ex-pills ex-pills-cols">
              <button
                v-for="t in typeOptions" :key="t" class="ex-pill" type="button"
                :class="{ on: filterType === t }" @click="pickFilter('type', t)"
              >{{ t }}</button>
            </div>
          </div>

          <div v-if="levelOptions.length > 1" class="ex-filter-group">
            <div class="ex-filter-label"><Icon name="target" size="sm" /> 等级选择</div>
            <div class="ex-pills ex-pills-cols">
              <button
                v-for="l in levelOptions" :key="l" class="ex-pill" type="button"
                :class="{ on: filterLevel === l }" @click="pickFilter('level', l)"
              >{{ l }}</button>
            </div>
          </div>

          <div class="ex-filter-group">
            <div class="ex-filter-label"><Icon name="layers" size="sm" /> 试卷套数</div>
            <div class="ex-pills">
              <button
                v-for="n in setOptions" :key="n" class="ex-pill" type="button"
                :class="{ on: filterSet === n }" @click="pickFilter('set', n)"
              >{{ setLabel(n) }}</button>
            </div>
          </div>

          <div class="ex-filter-group">
            <div class="ex-filter-label"><Icon name="clock" size="sm" /> 月份选择</div>
            <div class="ex-pills ex-pills-cols">
              <button
                v-for="m in monthOptions" :key="m" class="ex-pill" type="button"
                :class="{ on: filterMonth === m }" @click="pickFilter('month', m)"
              >{{ m }}月</button>
            </div>
          </div>

          <div class="ex-filter-group">
            <div class="ex-filter-label"><Icon name="star" size="sm" /> 年份选择</div>
            <div class="ex-pills ex-pills-cols3">
              <button
                v-for="y in yearOptions" :key="y" class="ex-pill" type="button"
                :class="{ on: filterYear === y }" @click="pickFilter('year', y)"
              >{{ y }}</button>
            </div>
          </div>
        </aside>

        <div class="ex-catalog-main">
          <div v-if="!filteredPapers.length" class="state-block">
            <div class="state-ic"><Icon name="layers" /></div>
            <b>没有符合条件的试卷</b>
            <p>换一个年份或月份试试。</p>
          </div>

          <div v-else class="ex-cards">
            <article v-for="p in filteredPapers" :key="p.id" class="ex-card">
              <div class="ex-card-head">
                <h3>{{ paperTitle(p) }}</h3>
                <span class="ex-card-year">{{ p.year }}年</span>
              </div>
              <div class="ex-card-tags">
                <span class="ex-chip">{{ setLabel(p.setNo) }}</span>
                <span class="ex-chip">{{ p.month }}月</span>
              </div>
              <div class="ex-card-time"><Icon name="clock" size="sm" /> {{ p.minutes }}分钟</div>

              <div class="ex-card-count">
                <span>已提交次数</span>
                <b>{{ p.attempts || 0 }}次</b>
              </div>
              <div class="ex-card-bar"><i :style="{ width: (p.bestScore || 0) + '%' }"></i></div>

              <div class="ex-card-foot">
                <button class="ex-btn ex-btn-dark" type="button" @click="startPaper(p)">开始考试</button>
                <button class="ex-btn ex-btn-line" type="button" @click="openAnswers(p)">
                  <Icon name="check" size="sm" /> 答案解析
                </button>
              </div>
            </article>
          </div>
        </div>
      </div>

      <!-- ===== 答案解析 ===== -->
      <div v-else-if="view === 'answers' && answerSheet">
        <button class="ex-back" type="button" @click="backToSubject">
          <Icon name="chevron" size="sm" /> 返回试卷
        </button>
        <div class="ex-subject-head">
          <div>
            <h2>{{ paperTitle(answerSheet) }}</h2>
            <div class="ex-meta">{{ answerSheet.total }} 道题 · 共 {{ answerSheet.answers.length }} 条解析</div>
          </div>
        </div>
        <div class="ex-answer-list">
          <div v-for="(a, i) in answerSheet.answers" :key="a.id" class="ex-answer">
            <div class="ex-answer-head">
              <span class="ex-review-no">{{ String(i + 1).padStart(2, '0') }}</span>
              <span v-if="a.section" class="ex-q-part">{{ a.section }}</span>
              <span class="ex-answer-key">答案 {{ a.answer }}</span>
            </div>
            <div class="ex-review-stem">{{ a.stem }}</div>
            <p class="ex-review-exp">{{ a.explanation || '暂无解析' }}</p>
          </div>
        </div>
      </div>

      <!-- ===== 历史成绩 ===== -->
      <div v-else-if="view === 'history'">
        <button class="ex-back" type="button" @click="backToSubjects">
          <Icon name="chevron" size="sm" /> 全部科目
        </button>
        <div class="ex-subject-head">
          <div>
            <h2>{{ subject?.name }} · 历史成绩</h2>
            <div class="ex-meta">最近 20 次练习记录</div>
          </div>
        </div>

        <div v-if="!history.length" class="state-block">
          <div class="state-ic"><Icon name="chart" /></div>
          <b>还没有练习记录</b>
          <p>先做一套题，成绩会记录在这里。</p>
        </div>
        <div v-else class="ex-hist-list">
          <div v-for="r in history" :key="r.id" class="ex-hist-row">
            <div class="ex-hist-main">
              <b>{{ r.title }}</b>
              <span class="ex-hist-sub">{{ formatTime(r.createdAt) }} · {{ r.section }}</span>
            </div>
            <div class="ex-hist-score">{{ r.score }}<small>分</small></div>
            <div class="ex-hist-detail">{{ r.correct }} / {{ r.total }} 题</div>
          </div>
        </div>
      </div>

      <!-- ===== 答题页：左侧试卷 + 右侧答题卡 ===== -->
      <div v-else-if="view === 'exam' && paper" class="ex-exam">
        <div class="ex-exam-main">
          <div class="ex-exam-top">
            <button class="ex-crumb" type="button" @click="backToSubject">
              <Icon name="chevron" size="sm" /> {{ paper.section === '全套真题' ? '阅读理解' : paper.section }}
            </button>
            <div v-if="tipVisible" class="ex-tip">
              <Icon name="spark" size="sm" /> 提示：选中文本可划词翻译、高亮标记、添加生词本
              <button class="ex-tip-x" type="button" @click="tipVisible = false">×</button>
            </div>
          </div>

          <div class="ex-part-head">
            <div class="ex-part-title">
              <h2>Part I Reading Comprehension</h2>
              <span class="ex-part-score">{{ partScore() }}</span>
            </div>
            <span class="ex-part-time">{{ paper.minutes }} minutes</span>
          </div>

          <div v-for="g in groups" :key="g.section" class="ex-section">
            <div class="ex-section-head">
              <span class="ex-sec-label">Section {{ g.letter }}</span>
              <span class="ex-sec-cn">{{ g.section }}</span>
            </div>

            <div v-for="(block, bi) in g.blocks" :key="bi" class="ex-block">
              <div v-if="block.passage" class="ex-passage">
                <div class="ex-passage-label">材料</div>
                <p v-for="(para, pi) in block.passage.split('\n\n')" :key="pi">{{ para }}</p>
              </div>
              <p class="ex-instr">
                Questions {{ block.questions[0].no }}<template v-if="block.questions.length > 1"> and {{ block.questions[block.questions.length - 1].no }}</template>
                are based on the {{ block.passage ? 'passage' : 'questions' }} above.
              </p>

              <div
                v-for="q in block.questions" :key="q.id" class="ex-q-card"
                :id="`exq-${q.id}`"
              >
                <div class="ex-q-title">
                  <span class="ex-q-no-txt">{{ q.no }}.</span>
                  <span class="ex-q-stem">{{ q.stem }}</span>
                </div>
                <button
                  v-for="(opt, oi) in q.options" :key="oi" class="ex-choice" type="button"
                  :class="{ on: answers[q.id] === optionKey(opt, oi) }"
                  :aria-checked="answers[q.id] === optionKey(opt, oi)"
                  role="radio"
                  @click="pick(q, optionKey(opt, oi))"
                >
                  <span class="ex-choice-mark"></span>
                  <span class="ex-choice-txt">{{ optionKey(opt, oi) }}) {{ opt.text }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <aside class="ex-palette">
          <div class="ex-pal-head">
            <b>{{ paperTitle(paper) }}</b>
            <span class="ex-pal-sub">{{ setLabel(paper.setNo) }}</span>
          </div>

          <div class="ex-pal-body">
            <div v-for="g in groups" :key="g.section" class="ex-pal-group">
              <div class="ex-pal-label">
                <b>{{ g.roman }}</b> {{ g.section }}
              </div>
              <div class="ex-pal-grid">
                <button
                  v-for="q in g.questions" :key="q.id" class="ex-pal-n" type="button"
                  :class="{ done: !!answers[q.id] }" @click="jumpTo(q.id)"
                >{{ q.no }}</button>
              </div>
            </div>
            <div class="ex-pal-meta">已答 {{ answeredCount }} / {{ total }} 题</div>
          </div>

          <div class="ex-pal-foot">
            <button class="ex-draft" type="button" @click="saveDraft">{{ draftTip ? '已保存' : '保存草稿' }}</button>
            <button class="ex-handin" type="button" :disabled="submitting" @click="submit">
              {{ submitting ? '判分中…' : '提交试卷' }}
            </button>
          </div>
        </aside>
      </div>

      <!-- ===== 成绩结果与逐题解析 ===== -->
      <div v-else-if="view === 'result' && result" class="ex-result">
        <div class="panel ex-score-panel">
          <div class="eyebrow">RESULT</div>
          <div class="ex-score-big">{{ result.score }}<span>分</span></div>
          <div class="ex-score-sub">答对 {{ result.correct }} / {{ result.total }} 题</div>
          <div class="ex-result-actions">
            <button class="ex-btn ex-btn-dark" type="button" @click="startPaper(paper)">
              <Icon name="play" size="sm" /> 再做一遍
            </button>
            <button class="ex-btn ex-btn-line" type="button" @click="backToSubject">返回试卷</button>
          </div>
        </div>

        <div class="panel ex-review-panel">
          <h3>逐题解析</h3>
          <div
            v-for="(q, i) in paper.questions" :key="q.id" class="ex-review"
            :class="detailOf(q.id)?.correct ? 'ok' : 'bad'"
          >
            <div class="ex-review-head">
              <span class="ex-review-no">{{ String(i + 1).padStart(2, '0') }}</span>
              <span class="ex-review-mark">
                <Icon :name="detailOf(q.id)?.correct ? 'check' : 'logout'" size="sm" />
                {{ detailOf(q.id)?.correct ? '答对' : '答错' }}
              </span>
            </div>
            <div class="ex-review-stem">{{ q.stem }}</div>
            <div class="ex-review-ans">
              你的选择：<b>{{ detailOf(q.id)?.picked || '未作答' }}</b>
              <span class="sep">·</span>
              正确答案：<b>{{ detailOf(q.id)?.answer }}</b>
            </div>
            <p class="ex-review-exp">{{ detailOf(q.id)?.explanation }}</p>
          </div>
        </div>
      </div>
    </template>
  </section>
</template>
