<!--
  文件：VocabBookView.vue
  职责：单本词书详情页，展示词条列表与掌握状态，支持搜索筛选、分页、单词详情弹窗、听写练习
  路由：/app/vocab/book/:bookId（query: dictate=1 自动打开听写）
  关键区块：词书头部信息、工具栏（搜索/筛选/听写入口）、词条列表与分页、单词详情弹窗、听写练习弹窗
-->
<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { get, post, put } from '../api/client'
import Icon from '../components/Icon.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const error = ref('')
const pageError = ref('')
const notice = ref('')
const book = ref(null)
const words = ref([])
const keyword = ref('')
const filter = ref('all')
const selected = ref(null)
const saving = ref(false)
const answered = ref(new Set())
const starting = ref(false)

// ---- 状态字典与筛选配置 ----
const statusLabel = { new: '未学', learning: '学习中', known: '已掌握' }
const FILTERS = [
  { key: 'all', label: '全部' },
  { key: 'new', label: '未学' },
  { key: 'learning', label: '学习中' },
  { key: 'known', label: '已掌握' }
]

// ---- 统计与筛选 ----
const counts = computed(() => {
  const total = words.value.length
  const known = words.value.filter((w) => w.status === 'known').length
  const learning = words.value.filter((w) => w.status === 'learning').length
  return { total, known, learning, new: total - known - learning }
})

const filteredWords = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return words.value.filter((w) => {
    if (filter.value !== 'all' && w.status !== filter.value) return false
    if (!q) return true
    return [w.word, w.meaning, w.en].some((v) => String(v || '').toLowerCase().includes(q))
  })
})

const progressPct = computed(() => {
  if (!counts.value.total) return 0
  return Math.round(((counts.value.known + counts.value.learning) / counts.value.total) * 100)
})

// ---- 分页 ----
const PAGE_SIZE = 50
const page = ref(1)
const jumpPage = ref('')
const pageCount = computed(() => Math.max(1, Math.ceil(filteredWords.value.length / PAGE_SIZE)))
const pagedWords = computed(() => {
  const start = (page.value - 1) * PAGE_SIZE
  return filteredWords.value.slice(start, start + PAGE_SIZE)
})
const pageStart = computed(() => (page.value - 1) * PAGE_SIZE + 1)

watch([keyword, filter], () => {
  page.value = 1
  jumpPage.value = ''
})

watch(pageCount, (total) => {
  if (page.value > total) page.value = total
})

function goPage(target) {
  page.value = Math.min(Math.max(1, target), pageCount.value)
  jumpPage.value = ''
}

function jumpToPage() {
  const target = Number.parseInt(String(jumpPage.value).trim(), 10)
  if (!Number.isInteger(target) || target < 1 || target > pageCount.value) {
    pageError.value = `请输入 1-${pageCount.value} 之间的页码`
    return
  }
  pageError.value = ''
  goPage(target)
}

function toneClass(tone) {
  return `tone-${tone || 'teal'}`
}

// ---- 数据获取：词书信息 + 词条列表 ----
async function load() {
  loading.value = true
  error.value = ''
  try {
    const bookId = route.params.bookId
    const [bookList, wordList] = await Promise.all([
      get('/vocab/books'),
      get(`/vocab/books/${bookId}/words`)
    ])
    book.value = bookList.find((b) => b.id === bookId) || null
    words.value = wordList
    if (!book.value) error.value = '词书不存在或已下线'
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await load()
  // 从词书列表点「听写练习」进入时，自动打开听写弹窗
  if (route.query.dictate === '1' && filteredWords.value.length) {
    openDictation()
    router.replace({ query: {} })
  }
})

// ---- 单词详情弹窗与发音 ----
const selectedIndex = ref(-1)

const hasNextWord = computed(() => {
  if (!selected.value) return false
  const list = filteredWords.value
  const idx = list.findIndex((w) => w.id === selected.value.id)
  return (idx === -1 ? selectedIndex.value : idx + 1) < list.length
})

const speaking = ref('')
let audioEl = null

function stopAudio() {
  if (audioEl) {
    audioEl.onended = null
    audioEl.onerror = null
    audioEl.pause()
    audioEl = null
  }
  if (window.speechSynthesis) window.speechSynthesis.cancel()
  speaking.value = ''
}

function speakFallback(word, accent) {
  const synth = window.speechSynthesis
  if (!synth) {
    speaking.value = ''
    pageError.value = '当前浏览器不支持语音播放'
    return
  }
  const lang = accent === 'uk' ? 'en-GB' : 'en-US'
  const utter = new SpeechSynthesisUtterance(word)
  utter.lang = lang
  utter.rate = 0.9
  const voice = (synth.getVoices() || []).find((v) => v.lang.replace('_', '-').toLowerCase() === lang.toLowerCase())
  if (voice) utter.voice = voice
  speaking.value = accent
  utter.onend = () => {
    if (speaking.value === accent) speaking.value = ''
  }
  utter.onerror = () => {
    speaking.value = ''
  }
  synth.speak(utter)
}

function speak(accent) {
  playWord(selected.value?.word, accent)
}

function playWord(word, accent) {
  if (!word) return
  stopAudio()
  // 有道词典发音：type=1 英音，type=2 美音；失败时回退到浏览器语音合成
  const type = accent === 'uk' ? 1 : 2
  try {
    audioEl = new Audio(`https://dict.youdao.com/dictvoice?audio=${encodeURIComponent(word)}&type=${type}`)
    speaking.value = accent
    audioEl.onended = () => {
      if (speaking.value === accent) speaking.value = ''
    }
    audioEl.onerror = () => speakFallback(word, accent)
    audioEl.play().catch(() => speakFallback(word, accent))
  } catch {
    speakFallback(word, accent)
  }
}

function openWord(word) {
  stopAudio()
  pageError.value = ''
  notice.value = ''
  selectedIndex.value = filteredWords.value.findIndex((w) => w.id === word.id)
  selected.value = word
}

function closeWord() {
  stopAudio()
  selected.value = null
}

function nextWord() {
  if (!selected.value) return
  const list = filteredWords.value
  const idx = list.findIndex((w) => w.id === selected.value.id)
  // 若当前单词因状态变化被筛选掉，使用记录的位置继续，仍能跳到它后面的单词
  const target = idx === -1 ? selectedIndex.value : idx + 1
  if (target < 0 || target >= list.length) {
    pageError.value = '已经是本词书的最后一个单词'
    return
  }
  pageError.value = ''
  notice.value = ''
  stopAudio()
  page.value = Math.floor(target / PAGE_SIZE) + 1
  selectedIndex.value = target
  selected.value = list[target]
}

// ---- 听写练习 ----
const dictOpen = ref(false)
const dictMode = ref('to-meaning')
const dictOrder = ref('order')
const dictSize = ref(20)
const dictWords = ref([])
const dictIndex = ref(0)
const dictWord = ref('')
const dictMeaning = ref('')
const dictResult = ref(null)
const dictRight = ref(0)
const dictWrong = ref(0)
const dictFinished = ref(false)

const dictCurrent = computed(() => dictWords.value[dictIndex.value] || null)
const dictTotal = computed(() => dictWords.value.length)
const dictAccuracy = computed(() => (dictTotal.value ? Math.round((dictRight.value / dictTotal.value) * 100) : 0))

function openDictation() {
  stopAudio()
  selected.value = null
  dictOpen.value = true
  dictWords.value = []
  dictIndex.value = 0
  dictWord.value = ''
  dictMeaning.value = ''
  dictResult.value = null
  dictRight.value = 0
  dictWrong.value = 0
  dictFinished.value = false
}

function closeDictation() {
  stopAudio()
  dictOpen.value = false
}

function shuffleWords(list) {
  const copy = [...list]
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

function speakChinese(text) {
  const synth = window.speechSynthesis
  if (!synth || !text) return
  stopAudio()
  const utter = new SpeechSynthesisUtterance(String(text))
  utter.lang = 'zh-CN'
  utter.rate = 0.95
  const voice = (synth.getVoices() || []).find((v) => v.lang.replace('_', '-').toLowerCase().startsWith('zh'))
  if (voice) utter.voice = voice
  speaking.value = 'zh'
  utter.onend = () => {
    if (speaking.value === 'zh') speaking.value = ''
  }
  utter.onerror = () => {
    speaking.value = ''
  }
  synth.speak(utter)
}

function playPrompt() {
  const item = dictCurrent.value
  if (!item) return
  if (dictMode.value === 'to-meaning') playWord(item.word, 'us')
  else speakChinese(item.meaning)
}

function startDictation() {
  const source = [...filteredWords.value]
  if (!source.length) return
  pageError.value = ''
  const ordered = dictOrder.value === 'random' ? shuffleWords(source) : source
  const size = dictSize.value === 0 ? ordered.length : Math.min(dictSize.value, ordered.length)
  dictWords.value = ordered.slice(0, size).map((w) => ({ word: w.word, meaning: w.meaning }))
  dictIndex.value = 0
  dictWord.value = ''
  dictMeaning.value = ''
  dictResult.value = null
  dictRight.value = 0
  dictWrong.value = 0
  dictFinished.value = false
  playPrompt()
}

// ---- 听写判分与流程控制 ----
function normalizeText(text) {
  return String(text || '').toLowerCase().replace(/[\s，,。.、；;：:！!？?（）()【】\[\]「」"'“”‘’]/g, '')
}

function meaningMatches(answer, meaning) {
  const input = normalizeText(answer)
  if (!input) return false
  const keys = String(meaning || '')
    .split(/[\s，,；;、/|]+/)
    .map(normalizeText)
    .filter((key) => key.length >= 2)
  if (!keys.length) return input === normalizeText(meaning)
  return keys.some((key) => input.includes(key) || key.includes(input))
}

function submitDictation() {
  const item = dictCurrent.value
  if (!item || dictResult.value) return
  const toMeaning = dictMode.value === 'to-meaning'
  if (toMeaning && !dictMeaning.value.trim()) {
    pageError.value = '请先写出汉语意思'
    return
  }
  if (!toMeaning && !dictWord.value.trim()) {
    pageError.value = '请先写出英文单词'
    return
  }
  pageError.value = ''
  if (toMeaning) {
    const meaningOk = meaningMatches(dictMeaning.value, item.meaning)
    dictResult.value = { meaningOk, correct: meaningOk }
    if (meaningOk) dictRight.value += 1
    else dictWrong.value += 1
    return
  }
  const wordOk = normalizeText(dictWord.value) === normalizeText(item.word)
  dictResult.value = { wordOk, correct: wordOk }
  if (wordOk) dictRight.value += 1
  else dictWrong.value += 1
}

function skipDictation() {
  const item = dictCurrent.value
  if (!item || dictResult.value) return
  stopAudio()
  pageError.value = ''
  dictWrong.value += 1
  dictWord.value = ''
  dictMeaning.value = ''
  if (dictIndex.value + 1 >= dictTotal.value) {
    dictFinished.value = true
    return
  }
  dictIndex.value += 1
  dictResult.value = null
  playPrompt()
}

function nextDictation() {
  if (!dictResult.value) return
  stopAudio()
  if (dictIndex.value + 1 >= dictTotal.value) {
    dictFinished.value = true
    return
  }
  dictIndex.value += 1
  dictWord.value = ''
  dictMeaning.value = ''
  dictResult.value = null
  playPrompt()
}

// ---- 标记认识 / 开始学习这本词书 ----
async function mark(known) {
  if (!selected.value || saving.value) return
  saving.value = true
  pageError.value = ''
  const word = selected.value
  try {
    const data = await post('/vocab/session/finish', {
      mode: 'learn',
      seconds: 0,
      results: [{ wordId: word.id, known }]
    })
    const updated = (data.words || []).find((item) => item.wordId === word.id)
    word.status = updated?.status || word.status
    answered.value.add(word.id)
    notice.value = word.status === 'known'
      ? `「${word.word}」已标记为已掌握，+${data.xpGained} XP`
      : `「${word.word}」已记录，再复习一次即可掌握，+${data.xpGained} XP`
  } catch (e) {
    pageError.value = e.message
  } finally {
    saving.value = false
  }
}

async function startLearning() {
  if (!book.value || starting.value) return
  starting.value = true
  pageError.value = ''
  try {
    await put('/vocab/state', { bookId: book.value.id })
    router.push({ path: '/app/vocab/session', query: { mode: 'learn' } })
  } catch (e) {
    pageError.value = e.message
  } finally {
    starting.value = false
  }
}
</script>

<template>
  <section class="view bd-view">
    <button class="bd-back" type="button" @click="router.push('/app/vocab')">
      <Icon name="arrow-left" size="sm" /> 返回词书
    </button>

    <div v-if="loading" class="state-block loading">正在打开词书…</div>
    <div v-else-if="error || !book" class="state-block">
      <div class="state-ic"><Icon name="book" /></div>
      <b>无法打开词书</b>
      <p>{{ error || '词书不存在' }}</p>
      <button class="btn btn-ink" @click="router.push('/app/vocab')">返回词书列表</button>
    </div>

    <template v-else>
      <!-- ===== 词书头部信息 ===== -->
      <div class="bd-hero" :class="toneClass(book.tone)">
        <div class="bd-hero-main">
          <div class="eyebrow">{{ book.en || 'WORD BOOK' }}</div>
          <h1>{{ book.name }}</h1>
          <p>{{ book.desc || '点击任意单词，随时查看释义、例句与记忆提示。' }}</p>
          <div class="bd-chips">
            <span>{{ book.tag || '核心词汇' }}</span>
            <span>{{ counts.total }} 词</span>
            <span>已掌握 {{ counts.known }}</span>
            <span>学习中 {{ counts.learning }}</span>
          </div>
        </div>
        <div class="bd-hero-side">
          <div class="bd-ring-text"><b>{{ progressPct }}%</b><span>学习进度</span></div>
          <div class="bd-track"><span :style="{ width: progressPct + '%' }"></span></div>
          <button class="btn btn-coral" type="button" :disabled="starting" @click="startLearning">
            {{ starting ? '正在进入…' : '开始学习这本' }}
          </button>
          <p class="bd-hint">将这本设为当前词书，进入闪卡学习</p>
        </div>
      </div>

      <div v-if="pageError" class="form-alert" role="alert">{{ pageError }}</div>
      <div v-if="notice" class="form-alert ok" role="status">{{ notice }}</div>

      <!-- ===== 工具栏：搜索 / 状态筛选 / 听写入口 ===== -->
      <div class="bd-toolbar">
        <input v-model="keyword" class="bd-search" type="search" placeholder="搜索单词、释义或英文解释" aria-label="搜索词条">
        <div class="bd-filters">
          <button
            v-for="f in FILTERS" :key="f.key" type="button" class="bd-filter"
            :class="{ active: filter === f.key }" @click="filter = f.key"
          >{{ f.label }}<em>{{ f.key === 'all' ? counts.total : counts[f.key] }}</em></button>
        </div>
        <button class="bd-dictate-entry" type="button" @click="openDictation">听写练习</button>
      </div>

      <!-- ===== 词条列表与分页 ===== -->
      <div class="panel bd-panel">
        <div class="panel-head">
          <h3>词书内容</h3>
          <span class="meta">共 {{ filteredWords.length }} 条 · 点击单词查看详情</span>
        </div>

        <div v-if="!words.length" class="state-block">这本词书还没有词条</div>
        <div v-else-if="!filteredWords.length" class="state-block">没有匹配的单词，换个关键词或筛选条件试试</div>
        <div v-else class="bd-list">
          <button
            v-for="(w, i) in pagedWords" :key="w.id" type="button" class="bd-row"
            @click="openWord(w)"
          >
            <span class="bd-idx">{{ String(pageStart + i).padStart(2, '0') }}</span>
            <span class="bd-word">
              <b>{{ w.word }}</b>
              <em v-if="w.ipa">{{ w.ipa }}</em>
            </span>
            <span class="bd-pos">{{ w.pos }}</span>
            <span class="bd-meaning">{{ w.meaning }}</span>
            <span class="bd-status" :class="`is-${w.status}`">{{ statusLabel[w.status] || '未学' }}</span>
            <span class="bd-arrow">→</span>
          </button>
        </div>
        <div v-if="pageCount > 1" class="bd-pager">
          <button type="button" class="bd-page-btn" :disabled="page === 1" @click="goPage(1)">首页</button>
          <button type="button" class="bd-page-btn" :disabled="page === 1" @click="goPage(page - 1)">上一页</button>
          <span class="bd-page-info">{{ page }} / {{ pageCount }}</span>
          <button type="button" class="bd-page-btn" :disabled="page === pageCount" @click="goPage(page + 1)">下一页</button>
          <button type="button" class="bd-page-btn" :disabled="page === pageCount" @click="goPage(pageCount)">末页</button>
          <span class="bd-jump">
            跳到
            <input
              v-model="jumpPage" class="bd-jump-input" type="number" min="1" :max="pageCount"
              placeholder="页码" @keyup.enter="jumpToPage"
            >
            页
            <button type="button" class="bd-page-btn" @click="jumpToPage">跳转</button>
          </span>
        </div>
      </div>
    </template>

    <!-- ===== 单词详情弹窗 ===== -->
    <div v-if="selected" class="bd-mask" @click.self="closeWord">
      <div class="bd-modal" role="dialog" aria-modal="true">
        <button class="bd-close" type="button" aria-label="关闭" @click="closeWord">×</button>
        <div class="bd-modal-top" :class="toneClass(selected.tone)">
          <span class="bd-scene">{{ selected.scene || 'CORE WORD' }}</span>
          <h2>{{ selected.word }}</h2>
          <div class="bd-ipa">
            <span v-if="selected.ipa">{{ selected.ipa }}</span>
            <em v-if="selected.pos">{{ selected.pos }}</em>
          </div>
          <div class="bd-pron">
            <button
              type="button" class="bd-pron-btn" :class="{ active: speaking === 'us' }"
              aria-label="播放美式发音" @click="speak('us')"
            >美音 US</button>
            <button
              type="button" class="bd-pron-btn" :class="{ active: speaking === 'uk' }"
              aria-label="播放英式发音" @click="speak('uk')"
            >英音 UK</button>
          </div>
        </div>
        <div class="bd-modal-body">
          <div class="bd-def">{{ selected.meaning }}<span v-if="selected.en">{{ selected.en }}</span></div>
          <div v-if="selected.example" class="bd-example">
            <p>{{ selected.example }}</p>
            <p v-if="selected.cn">{{ selected.cn }}</p>
          </div>
          <div v-if="selected.mnemonic" class="bd-mnemonic"><Icon name="spark" size="sm" /> {{ selected.mnemonic }}</div>
          <div v-if="selected.colloc && selected.colloc.length" class="bd-colloc">
            <span v-for="c in selected.colloc" :key="c">{{ c }}</span>
          </div>
          <div class="bd-modal-actions">
            <div class="bd-mark-actions">
              <template v-if="!answered.has(selected.id)">
                <button class="btn btn-soft" type="button" :disabled="saving" @click="mark(false)">还不熟</button>
                <button class="btn btn-coral" type="button" :disabled="saving" @click="mark(true)">认识</button>
              </template>
              <p v-else class="bd-muted">本次已记录学习结果，可继续浏览其它单词。</p>
            </div>
            <button class="btn btn-ink bd-next" type="button" :disabled="!hasNextWord" @click="nextWord">
              下一个单词 →
            </button>
          </div>
        </div>
      </div>
    </div>
    <!-- ===== 听写练习弹窗（设置 / 答题 / 结算） ===== -->
    <div v-if="dictOpen" class="bd-mask" @click.self="closeDictation">
      <div class="bd-dictate" role="dialog" aria-modal="true">
        <button class="bd-close" type="button" aria-label="关闭" @click="closeDictation">×</button>
        <div class="bd-dictate-head">
          <div class="eyebrow">DICTATION</div>
          <h2>听写练习</h2>
          <p class="bd-muted">先选练习模式，再开始听写。</p>
        </div>

        <div v-if="!dictWords.length" class="bd-dictate-body">
          <div class="bd-dictate-field">
            <label>练习模式</label>
            <div class="bd-choice">
              <button type="button" :class="{ active: dictMode === 'to-meaning' }" @click="dictMode = 'to-meaning'">听单词读音 · 写汉语意思</button>
              <button type="button" :class="{ active: dictMode === 'to-word' }" @click="dictMode = 'to-word'">看汉语意思 · 写单词</button>
            </div>
          </div>
          <div class="bd-dictate-field">
            <label>出题顺序</label>
            <div class="bd-choice">
              <button type="button" :class="{ active: dictOrder === 'order' }" @click="dictOrder = 'order'">顺序</button>
              <button type="button" :class="{ active: dictOrder === 'random' }" @click="dictOrder = 'random'">乱序</button>
            </div>
          </div>
          <div class="bd-dictate-field">
            <label>题目数量</label>
            <div class="bd-choice">
              <button
                v-for="n in [10, 20, 50]" :key="n" type="button"
                :class="{ active: dictSize === n }" @click="dictSize = n"
              >{{ n }} 题</button>
              <button type="button" :class="{ active: dictSize === 0 }" @click="dictSize = 0">全部</button>
            </div>
          </div>
          <p class="bd-muted">范围：当前筛选结果 {{ filteredWords.length }} 个单词</p>
          <div class="bd-dictate-actions">
            <button class="btn btn-coral" type="button" :disabled="!filteredWords.length" @click="startDictation">开始听写</button>
          </div>
        </div>

        <div v-else-if="dictFinished" class="bd-dictate-body">
          <div class="bd-dictate-score">
            <b>{{ dictRight }}</b><span>/ {{ dictTotal }} 题</span>
          </div>
          <p class="bd-muted">正确率 {{ dictAccuracy }}% · 答错 {{ dictWrong }} 题</p>
          <div class="bd-dictate-actions">
            <button class="btn btn-coral" type="button" @click="startDictation">再听写一轮</button>
            <button class="btn btn-soft" type="button" @click="closeDictation">完成</button>
          </div>
        </div>

        <div v-else-if="dictCurrent" class="bd-dictate-body">
          <div v-if="pageError" class="form-alert">{{ pageError }}</div>
          <div class="bd-dictate-progress">
            <span>第 {{ dictIndex + 1 }} / {{ dictTotal }} 题</span>
            <span>正确 {{ dictRight }} · 答错 {{ dictWrong }}</span>
          </div>
          <template v-if="dictMode === 'to-meaning'">
            <div class="bd-dictate-audio">
              <button type="button" class="bd-pron-btn" :class="{ active: speaking === 'us' }" @click="playWord(dictCurrent.word, 'us')">美音 US</button>
              <button type="button" class="bd-pron-btn" :class="{ active: speaking === 'uk' }" @click="playWord(dictCurrent.word, 'uk')">英音 UK</button>
            </div>
            <input
              v-model="dictMeaning" class="bd-dictate-input" type="text" placeholder="听发音，写出汉语意思"
              :disabled="!!dictResult" @keyup.enter="submitDictation"
            >
          </template>
          <template v-else>
            <div class="bd-dictate-prompt">
              <span>汉语意思</span>
              <b>{{ dictCurrent.meaning }}</b>
            </div>
            <div class="bd-dictate-audio">
              <button type="button" class="bd-pron-btn" :class="{ active: speaking === 'zh' }" @click="speakChinese(dictCurrent.meaning)">播放汉语意思</button>
            </div>
            <input
              v-model="dictWord" class="bd-dictate-input" type="text" placeholder="看汉语意思，写出英文单词"
              :disabled="!!dictResult" @keyup.enter="submitDictation"
            >
          </template>
          <div v-if="dictResult" class="bd-dictate-feedback" :class="dictResult.correct ? 'ok' : 'bad'">
            <template v-if="dictMode === 'to-meaning'">
              <p>汉语意思：{{ dictResult.meaningOk ? '正确' : '错误' }}</p>
              <p v-if="!dictResult.meaningOk">正确答案：{{ dictCurrent.meaning }}</p>
            </template>
            <template v-else>
              <p>单词：{{ dictResult.wordOk ? '正确' : '错误' }}</p>
              <p v-if="!dictResult.wordOk">正确答案：{{ dictCurrent.word }}</p>
              <p>汉语意思：{{ dictCurrent.meaning }}</p>
            </template>
          </div>
          <div class="bd-dictate-actions">
            <button v-if="!dictResult" class="btn btn-soft" type="button" @click="skipDictation">忘记了</button>
            <button v-if="!dictResult" class="btn btn-coral" type="button" @click="submitDictation">提交答案</button>
            <button v-else class="btn btn-ink" type="button" @click="nextDictation">
              {{ dictIndex + 1 >= dictTotal ? '查看结果' : '下一个单词 →' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* ===== 词书头部 / 工具栏 / 列表与分页 ===== */
.bd-back{display:inline-flex;align-items:center;gap:6px;border:0;background:none;color:var(--muted);font-size:12.5px;cursor:pointer;padding:0;margin-bottom:16px}
.bd-back:hover{color:var(--ink)}
.bd-hero{display:flex;justify-content:space-between;gap:24px;background:var(--art-bg2,var(--paper-2));border:1px solid var(--line);border-radius:22px;padding:26px 28px;margin-bottom:20px}
.bd-hero-main h1{font-family:Georgia,"Microsoft YaHei UI",serif;font-size:30px;font-weight:400;margin:6px 0 8px;color:var(--art-ink,var(--ink))}
.bd-hero-main p{font-size:13px;color:var(--muted);max-width:520px;line-height:1.8}
.bd-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.bd-chips span{font-size:11px;padding:5px 10px;border-radius:999px;background:#fff;border:1px solid var(--line);color:var(--art-ink,var(--ink))}
.bd-hero-side{min-width:200px;text-align:right;display:flex;flex-direction:column;gap:10px;align-items:flex-end}
.bd-ring-text b{font-family:Georgia,serif;font-size:34px;font-weight:400;color:var(--art-ink,var(--ink))}
.bd-ring-text span{display:block;font-size:11px;color:var(--muted)}
.bd-track{width:100%;height:6px;border-radius:999px;background:#fff;overflow:hidden;border:1px solid var(--line)}
.bd-track span{display:block;height:100%;background:var(--coral);border-radius:999px;transition:width .3s}
.bd-hint{font-size:10.5px;color:var(--muted)}
.bd-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-bottom:14px}
.bd-search{flex:1;min-width:220px;height:38px;border:1px solid var(--line);border-radius:12px;padding:0 14px;font-size:13px;background:#fff;outline:none}
.bd-search:focus{border-color:var(--coral)}
.bd-filters{display:flex;gap:6px;flex-wrap:wrap}
.bd-filter{border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font-size:12px;color:var(--muted);cursor:pointer;display:inline-flex;gap:6px;align-items:center}
.bd-filter em{font-style:normal;font-size:10.5px;background:var(--bg-soft,var(--paper-2));padding:1px 6px;border-radius:999px}
.bd-filter.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.bd-filter.active em{background:rgba(255,255,255,.18);color:#fff}
.bd-panel{padding:6px 0 0;overflow:hidden}
.bd-panel .panel-head{padding:14px 20px 10px}
.bd-list{display:flex;flex-direction:column}
.bd-pager{display:flex;align-items:center;justify-content:center;gap:10px;padding:14px 20px;border-top:1px solid var(--line);flex-wrap:wrap}
.bd-page-btn{border:1px solid var(--line);background:#fff;border-radius:10px;padding:6px 12px;font-size:12px;color:var(--ink-2);cursor:pointer}
.bd-page-btn:disabled{color:var(--muted-2);cursor:not-allowed;background:var(--paper-2)}
.bd-page-info{font-size:12px;color:var(--muted);min-width:64px;text-align:center}
.bd-jump{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--muted)}
.bd-jump-input{width:64px;height:30px;border:1px solid var(--line);border-radius:10px;padding:0 8px;font-size:12px;background:#fff;outline:none;text-align:center}
.bd-jump-input:focus{border-color:var(--coral)}
.bd-row{display:grid;grid-template-columns:40px minmax(140px,1.1fr) 52px minmax(160px,1.8fr) 86px 20px;align-items:center;gap:12px;padding:13px 20px;border:0;border-top:1px solid var(--line);background:#fff;text-align:left;cursor:pointer;transition:background .15s}
.bd-row:hover{background:var(--paper-2)}
.bd-idx{font-size:11px;color:var(--muted);font-family:Georgia,serif}
.bd-word b{display:block;font-size:15px;color:var(--ink)}
.bd-word em{font-style:normal;font-size:11px;color:var(--muted)}
.bd-pos{font-size:11px;color:var(--muted)}
.bd-meaning{font-size:12.5px;color:var(--ink-2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bd-status{font-size:10.5px;text-align:center;padding:4px 8px;border-radius:999px;background:var(--paper-2);color:var(--muted)}
.bd-status.is-learning{background:var(--coral-soft);color:var(--coral-dark)}
.bd-status.is-known{background:var(--teal-soft);color:var(--teal-dark)}
.bd-arrow{color:var(--muted);font-size:13px}
/* ===== 单词详情弹窗 ===== */
.bd-mask{position:fixed;inset:0;background:rgba(18,38,58,.42);display:flex;align-items:center;justify-content:center;padding:24px;z-index:80}
.bd-modal{width:min(520px,100%);max-height:86vh;overflow:auto;background:#fff;border-radius:22px;box-shadow:0 30px 80px rgba(18,38,58,.25);position:relative}
.bd-close{position:absolute;right:14px;top:12px;border:0;background:rgba(255,255,255,.7);width:30px;height:30px;border-radius:50%;font-size:18px;line-height:1;cursor:pointer;color:var(--ink)}
.bd-modal-top{padding:26px 26px 22px;background:var(--art-bg1,var(--teal-soft))}
.bd-scene{font-size:10.5px;letter-spacing:.14em;color:var(--art-ink,var(--teal-dark));text-transform:uppercase}
.bd-modal-top h2{font-family:Georgia,serif;font-size:34px;font-weight:400;margin:8px 0 6px;color:var(--art-ink,var(--teal-dark))}
.bd-ipa{display:flex;gap:10px;font-size:12px;color:var(--art-ink,var(--teal-dark));opacity:.8}
.bd-ipa em{font-style:normal}
.bd-pron{display:flex;gap:8px;margin-top:12px}
.bd-pron-btn{border:1px solid rgba(0,0,0,.12);background:rgba(255,255,255,.7);border-radius:999px;padding:5px 13px;font-size:11.5px;color:var(--art-ink,var(--teal-dark));cursor:pointer;transition:background .15s,color .15s}
.bd-pron-btn:hover{background:#fff}
.bd-pron-btn.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.bd-modal-body{padding:22px 26px 26px;display:flex;flex-direction:column;gap:14px}
.bd-def{font-size:15px;color:var(--ink);line-height:1.7}
.bd-def span{display:block;font-size:12px;color:var(--muted);margin-top:4px}
.bd-example{background:var(--paper-2);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.bd-example p{font-size:12.5px;line-height:1.8;color:var(--ink-2);margin:0}
.bd-example p+p{color:var(--muted);font-size:12px;margin-top:4px}
.bd-mnemonic{display:flex;gap:8px;align-items:flex-start;font-size:12px;line-height:1.8;color:var(--coral-dark);background:var(--coral-soft);border-radius:12px;padding:11px 13px}
.bd-colloc{display:flex;flex-wrap:wrap;gap:6px}
.bd-colloc span{font-size:11px;padding:4px 9px;border-radius:999px;background:var(--paper-2);color:var(--ink-2)}
.bd-modal-actions{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:4px;flex-wrap:wrap}
.bd-mark-actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.bd-next:disabled{opacity:.45;cursor:not-allowed}
.bd-muted{font-size:12px;color:var(--muted);margin:4px 0 0}
/* ===== 听写练习弹窗 ===== */
.bd-dictate-entry{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:9px 16px;font-size:12.5px;cursor:pointer;white-space:nowrap}
.bd-dictate-entry:hover{background:var(--ink);color:#fff;border-color:var(--ink)}
.bd-dictate{width:min(520px,100%);max-height:86vh;overflow:auto;background:#fff;border-radius:22px;box-shadow:0 30px 80px rgba(18,38,58,.25);position:relative}
.bd-dictate-head{padding:26px 26px 8px;background:var(--art-bg1,var(--teal-soft));border-radius:22px 22px 0 0}
.bd-dictate-head h2{font-family:Georgia,serif;font-size:28px;font-weight:400;margin:6px 0 4px;color:var(--art-ink,var(--teal-dark))}
.bd-dictate-body{padding:18px 26px 26px;display:flex;flex-direction:column;gap:14px}
.bd-dictate-field{display:flex;flex-direction:column;gap:8px}
.bd-dictate-field label{font-size:12px;color:var(--muted)}
.bd-choice{display:flex;flex-wrap:wrap;gap:8px}
.bd-choice button{border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 14px;font-size:12px;color:var(--ink-2);cursor:pointer}
.bd-choice button.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.bd-dictate-progress{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}
.bd-dictate-audio{display:flex;gap:8px}
.bd-dictate-prompt{display:flex;flex-direction:column;gap:4px;background:var(--paper-2);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.bd-dictate-prompt span{font-size:11px;color:var(--muted);letter-spacing:.08em}
.bd-dictate-prompt b{font-family:Georgia,"Microsoft YaHei UI",serif;font-size:20px;font-weight:400;color:var(--ink);line-height:1.6}
.bd-dictate-input{height:44px;border:1px solid var(--line);border-radius:12px;padding:0 14px;font-size:14px;background:#fff;outline:none}
.bd-dictate-input:focus{border-color:var(--coral)}
.bd-dictate-input:disabled{background:var(--paper-2);color:var(--ink-2)}
.bd-dictate-feedback{border-radius:12px;padding:12px 14px;font-size:12.5px;line-height:1.8;display:flex;flex-direction:column;gap:4px}
.bd-dictate-feedback.ok{background:var(--teal-soft);color:var(--teal-dark)}
.bd-dictate-feedback.bad{background:var(--coral-soft);color:var(--coral-dark)}
.bd-dictate-feedback p{margin:0}
.bd-dictate-actions{display:flex;justify-content:flex-end;gap:10px;margin-top:2px}
.bd-dictate-score{display:flex;align-items:baseline;gap:6px}
.bd-dictate-score b{font-family:Georgia,serif;font-size:42px;font-weight:400;color:var(--ink)}
.bd-dictate-score span{font-size:13px;color:var(--muted)}
@media (max-width:760px){
  .bd-hero{flex-direction:column}
  .bd-hero-side{align-items:stretch;text-align:left;min-width:0}
  .bd-row{grid-template-columns:28px 1fr 70px 18px;row-gap:4px}
  .bd-pos,.bd-meaning{display:none}
}
</style>
