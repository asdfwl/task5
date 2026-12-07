<!--
  文件：AssessmentView.vue
  职责：分级测评页（听力 / 口语 / 词汇量），免注册测评并输出 CEFR 等级与学习建议
  路由：/assessment/:type（type: listening | speaking | vocabulary）
  关键区块：测评流程（intro/select/warmup/quiz/result）、内置三套题库与评分规则
-->
<script setup>
import { computed, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import Icon from '../components/Icon.vue'
import RingProgress from '../components/RingProgress.vue'

const route = useRoute()
const type = computed(() => route.params.type)

const phase = ref('intro') // intro | select | warmup | quiz | result
const qIndex = ref(0)
const answers = ref([]) // { correct, score }
const picking = ref(false)

// ===================== 听力题库 =====================
const LISTENING = [
  { level: 'A1', audio: "Excuse me, what time is it? It's three o'clock. Thank you very much.", q: 'What time is it?', opts: ['Two o’clock', 'Three o’clock', 'Four o’clock', 'Five o’clock'], ans: 1 },
  { level: 'A1', audio: "I would like a cup of coffee, please. Here you are. That's two dollars. Thank you.", q: 'What does the person want?', opts: ['A cup of tea', 'A glass of water', 'A cup of coffee', 'A sandwich'], ans: 2 },
  { level: 'A2', audio: "Hi, how was your weekend? It was great. I went to the park with my family and we had a picnic. The weather was sunny.", q: 'What did the speaker do last weekend?', opts: ['Stayed at home', 'Went to the park for a picnic', 'Went shopping', 'Visited a museum'], ans: 1 },
  { level: 'A2', audio: "The train to London leaves at eight forty-five from platform three. Please mind the gap when boarding.", q: 'When does the train to London leave?', opts: ['8:15', '8:30', '8:45', '9:15'], ans: 2 },
  { level: 'B1', audio: "I've been working on this project for three months now. It's challenging but I'm learning a lot. My manager said he's happy with my progress so far.", q: 'How does the speaker feel about the project?', opts: ['Bored and wants to quit', 'Challenged but learning', 'Confused about the goals', 'Worried about deadlines'], ans: 1 },
  { level: 'B1', audio: "If you'd like to return the item, please bring your receipt within thirty days. Items without a receipt can only be exchanged, not refunded.", q: 'What is required for a refund?', opts: ['The item must be unused', 'A receipt within 30 days', 'The original packaging', 'A manager’s approval'], ans: 1 },
  { level: 'B2', audio: "Despite the economic downturn, the company managed to increase its market share by diversifying into renewable energy. Analysts predict further growth next quarter.", q: 'How did the company grow during the downturn?', opts: ['By cutting jobs', 'By raising prices', 'By entering renewable energy', 'By reducing marketing costs'], ans: 2 },
  { level: 'B2', audio: "I'd argue that remote work, while boosting productivity, has eroded the spontaneous collaboration that once fueled innovation in our industry.", q: 'What is the speaker’s main concern about remote work?', opts: ['Lower productivity', 'Loss of spontaneous collaboration', 'Higher office costs', 'Poor internet connections'], ans: 1 },
  { level: 'C1', audio: "The committee's decision, although ostensibly based on fiscal prudence, was in reality a calculated maneuver to marginalize dissenting voices within the party.", q: 'What does the speaker imply about the committee’s decision?', opts: ['It was financially responsible', 'It was a political move to silence opposition', 'It was approved unanimously', 'It improved transparency'], ans: 1 },
  { level: 'C1', audio: "Her nuanced interpretation of the text deftly wove together postcolonial theory and feminist critique, offering a fresh lens through which to reconsider the canonical work.", q: 'What did her interpretation achieve?', opts: ['A summary of existing theories', 'A new perspective combining two critical approaches', 'A rejection of the canonical work', 'A historical biography of the author'], ans: 1 }
]

// ===================== 口语题库 =====================
const SPEAKING = [
  { level: 'A1', prompt: '请大声朗读：Hello, my name is... and I am from...', keywords: ['hello', 'name', 'from'], minWords: 3 },
  { level: 'A1', prompt: '请用英语说：我喜欢苹果和香蕉。', keywords: ['like', 'apple', 'banana'], minWords: 3 },
  { level: 'A2', prompt: '请描述你今天早上吃了什么，至少说两句话。', keywords: ['breakfast', 'eat', 'morning'], minWords: 8 },
  { level: 'A2', prompt: '请介绍你的一个爱好，说说你为什么喜欢它。', keywords: ['hobby', 'enjoy', 'because'], minWords: 10 },
  { level: 'B1', prompt: '请描述一次你印象深刻的旅行，包括去了哪里、做了什么。', keywords: ['travel', 'went', 'visited', 'enjoyed'], minWords: 20 },
  { level: 'B1', prompt: '请谈谈你对在线学习的看法，优点和缺点各举一个。', keywords: ['online', 'advantage', 'disadvantage', 'learn'], minWords: 25 },
  { level: 'B2', prompt: '请就"科技是否让人们更孤独"这一话题发表你的观点。', keywords: ['technology', 'lonely', 'connect', 'opinion'], minWords: 35 },
  { level: 'C1', prompt: '请分析全球化对本土文化的影响，并给出你的立场。', keywords: ['globalization', 'culture', 'impact', 'however'], minWords: 45 }
]

// ===================== 词汇题库 =====================
// 预热词：简单常见词，只判断认识/不认识/不确定
const WARMUP_KIDS = ['apple', 'water', 'book', 'happy']
const WARMUP_ADULT = ['kitchen', 'friend', 'water', 'school']

// 正式测试：每题2个图卡选项（emoji插图+中文释义），correct 为正确选项索引；-1 表示没有正确答案
const VOCAB_KIDS = [
  { word: 'date', options: [{ emoji: '🧍', label: '样子,姿势' }, { emoji: '📅', label: '日期,会晤时间' }], correct: 1 },
  { word: 'apple', options: [{ emoji: '🍎', label: '苹果' }, { emoji: '🍌', label: '香蕉' }], correct: 0 },
  { word: 'school', options: [{ emoji: '🏥', label: '医院' }, { emoji: '🏫', label: '学校' }], correct: 1 },
  { word: 'friend', options: [{ emoji: '👫', label: '朋友' }, { emoji: '👨‍👩‍👧', label: '家人' }], correct: 0 },
  { word: 'water', options: [{ emoji: '🔥', label: '火' }, { emoji: '💧', label: '水' }], correct: 1 },
  { word: 'book', options: [{ emoji: '📖', label: '书' }, { emoji: '✏️', label: '铅笔' }], correct: 0 },
  { word: 'happy', options: [{ emoji: '😢', label: '伤心的' }, { emoji: '😄', label: '开心的' }], correct: 1 },
  { word: 'run', options: [{ emoji: '🏃', label: '跑' }, { emoji: '🧎', label: '跪' }], correct: 0 },
  { word: 'eat', options: [{ emoji: '🍽️', label: '吃' }, { emoji: '😴', label: '睡觉' }], correct: 0 },
  { word: 'play', options: [{ emoji: '🎮', label: '玩耍' }, { emoji: '📚', label: '学习' }], correct: 0 }
]

const VOCAB_ADULT = [
  { word: 'kitchen', options: [{ emoji: '🍳', label: '厨房' }, { emoji: '🛏️', label: '卧室' }], correct: 0 },
  { word: 'achieve', options: [{ emoji: '🏆', label: '获得,实现' }, { emoji: '🚫', label: '失去' }], correct: 0 },
  { word: 'obvious', options: [{ emoji: '❓', label: '复杂的' }, { emoji: '👁️', label: '明显的' }], correct: 1 },
  { word: 'reluctant', options: [{ emoji: '😊', label: '愿意的' }, { emoji: '😒', label: '不情愿的' }], correct: 1 },
  { word: 'enhance', options: [{ emoji: '📉', label: '减少' }, { emoji: '📈', label: '增强' }], correct: 1 },
  { word: 'controversy', options: [{ emoji: '🤝', label: '协议' }, { emoji: '⚔️', label: '争议' }], correct: 1 },
  { word: 'ubiquitous', options: [{ emoji: '🦄', label: '稀有的' }, { emoji: '🌍', label: '无处不在的' }], correct: 1 },
  { word: 'paradigm', options: [{ emoji: '🔄', label: '悖论' }, { emoji: '📐', label: '范例,范式' }], correct: 1 },
  { word: 'journey', options: [{ emoji: '✈️', label: '旅行' }, { emoji: '💼', label: '工作' }], correct: 0 },
  { word: 'decide', options: [{ emoji: '🤔', label: '决定' }, { emoji: '🙅', label: '拒绝' }], correct: 0 }
]

// ===================== 元信息 =====================
const META = {
  listening: { title: '听力等级测评', icon: 'play', color: 'var(--teal)', bg: 'var(--teal-soft)', desc: '听对话，选答案。共 10 题，约 8 分钟。', tag: 'LISTENING' },
  speaking: { title: '口语等级测评', icon: 'mic', color: 'var(--coral-dark)', bg: 'var(--coral-soft)', desc: '对着麦克风说英语，AI 识别并评分。共 8 题，约 10 分钟。', tag: 'SPEAKING' },
  vocabulary: { title: '词汇量等级测评', icon: 'book', color: '#98701E', bg: 'var(--gold-soft)', desc: '看单词选释义，估算你的词汇量。', tag: 'VOCABULARY' }
}

const meta = computed(() => META[type.value] || META.listening)
const current = computed(() => {
  if (type.value === 'vocabulary') return (selectedBank.value || [])[qIndex.value]
  return (BANK[type.value] || [])[qIndex.value]
})
const progress = computed(() => {
  const total = (selectedBank.value && selectedBank.value.length) || (BANK[type.value]?.length || 0)
  return Math.round((qIndex.value / total) * 100)
})

// ===================== 听力：语音合成 =====================
let synthUtter = null
const playing = ref(false)
function playAudio(text) {
  if (!('speechSynthesis' in window)) { alert('当前浏览器不支持语音合成，请使用 Chrome/Edge。'); return }
  window.speechSynthesis.cancel()
  const u = new SpeechSynthesisUtterance(text)
  u.lang = 'en-US'; u.rate = 0.95; u.pitch = 1
  u.onstart = () => { playing.value = true }
  u.onend = () => { playing.value = false }
  u.onerror = () => { playing.value = false }
  synthUtter = u
  window.speechSynthesis.speak(u)
}
onUnmounted(() => { if (synthUtter) window.speechSynthesis.cancel(); stopRecognition() })

// ===================== 口语：语音识别 =====================
const recSupported = ref('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)
let recognition = null
const recording = ref(false)
const transcript = ref('')
function startRecognition() {
  if (!recSupported.value) { alert('当前浏览器不支持语音识别，请使用 Chrome/Edge。'); return }
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  recognition = new SR()
  recognition.lang = 'en-US'
  recognition.continuous = false
  recognition.interimResults = false
  transcript.value = ''
  recognition.onresult = (e) => { transcript.value = e.results[0][0].transcript }
  recognition.onerror = (e) => { recording.value = false; alert('识别出错：' + e.error) }
  recognition.onend = () => { recording.value = false }
  recognition.start()
  recording.value = true
}
function stopRecognition() { if (recognition) { try { recognition.stop() } catch {} recognition = null } recording.value = false }

// ===================== 词汇：测试类型选择 =====================
const vocabType = ref(null) // 'kids' | 'adult'
const selectedBank = computed(() => vocabType.value === 'kids' ? VOCAB_KIDS : vocabType.value === 'adult' ? VOCAB_ADULT : null)
const warmupBank = computed(() => vocabType.value === 'kids' ? WARMUP_KIDS : WARMUP_ADULT)
const warmupIndex = ref(0)
const currentWarmup = computed(() => warmupBank.value[warmupIndex.value])

// 预计词汇量区间（动态更新）
const vocabRange = ref([0, 0])
const showAnswer = ref(false)

function startVocab(t) {
  vocabType.value = t
  warmupIndex.value = 0
  vocabRange.value = t === 'kids' ? [300, 1200] : [1500, 5000]
  phase.value = 'warmup'
}

function answerWarmup(known) {
  // known: 'know' | 'unknown' | 'unsure'
  // 预热：认识则上调区间下限，不认识则下调
  if (known === 'know') {
    vocabRange.value = [vocabRange.value[0] + 150, vocabRange.value[1] + 300]
  } else if (known === 'unknown') {
    vocabRange.value = [Math.max(100, vocabRange.value[0] - 100), vocabRange.value[1] - 200]
  }
  if (warmupIndex.value < warmupBank.value.length - 1) {
    warmupIndex.value++
  } else {
    startQuiz()
  }
}

function skipWarmup() { startQuiz() }

function startQuiz() {
  qIndex.value = 0
  answers.value = []
  showAnswer.value = false
  phase.value = 'quiz'
}

// ===================== 词汇：答题 =====================
function pickVocabOption(idx) {
  if (picking.value) return
  picking.value = true
  const c = current.value
  const correct = idx === c.correct
  if (correct) {
    vocabRange.value = [vocabRange.value[0] + 200, vocabRange.value[1] + 500]
  } else {
    vocabRange.value = [Math.max(100, vocabRange.value[0] - 100), Math.max(vocabRange.value[0] + 200, vocabRange.value[1] - 300)]
  }
  answers.value.push({ correct, score: correct ? 1 : 0 })
  setTimeout(next, 500)
}

function pickNoAnswer() {
  if (picking.value) return
  picking.value = true
  const c = current.value
  // 如果正确答案确实是 -1（没有正确答案），算对；否则算错
  const correct = c.correct === -1
  if (correct) vocabRange.value = [vocabRange.value[0] + 200, vocabRange.value[1] + 500]
  else vocabRange.value = [Math.max(100, vocabRange.value[0] - 100), Math.max(vocabRange.value[0] + 200, vocabRange.value[1] - 300)]
  answers.value.push({ correct, score: correct ? 1 : 0 })
  setTimeout(next, 500)
}

function pickDontKnow() {
  if (picking.value) return
  picking.value = true
  vocabRange.value = [Math.max(100, vocabRange.value[0] - 150), Math.max(vocabRange.value[0] + 200, vocabRange.value[1] - 400)]
  answers.value.push({ correct: false, score: 0 })
  setTimeout(next, 400)
}

// ===================== 听力/口语：作答 =====================
function answerListening(idx) {
  if (picking.value) return
  picking.value = true
  const correct = idx === current.value.ans
  answers.value.push({ correct, score: correct ? 1 : 0 })
  setTimeout(next, 500)
}

function submitSpeaking() {
  if (picking.value) return
  picking.value = true
  const text = transcript.value.toLowerCase()
  const words = text.split(/\s+/).filter(Boolean)
  const hit = current.value.keywords.filter(k => text.includes(k)).length
  const ratio = hit / current.value.keywords.length
  const wordOk = words.length >= current.value.minWords
  const score = ratio * 0.7 + (wordOk ? 0.3 : 0.3 * (words.length / current.value.minWords))
  answers.value.push({ correct: score >= 0.5, score: Math.min(1, score) })
  setTimeout(next, 600)
}

function next() {
  picking.value = false
  transcript.value = ''
  showAnswer.value = false
  const bank = type.value === 'vocabulary' ? selectedBank.value : BANK[type.value]
  if (qIndex.value < bank.length - 1) {
    qIndex.value++
  } else {
    phase.value = 'result'
  }
}

function start() {
  if (type.value === 'vocabulary') { phase.value = 'select'; return }
  qIndex.value = 0
  answers.value = []
  picking.value = false
  phase.value = 'quiz'
}

function restart() {
  phase.value = 'intro'
  qIndex.value = 0
  answers.value = []
  vocabType.value = null
  warmupIndex.value = 0
  vocabRange.value = [0, 0]
}

// ===================== 评分 → CEFR =====================
const totalScore = computed(() => answers.value.reduce((s, a) => s + a.score, 0))
const rawScore = computed(() => answers.value.filter(a => a.correct).length)
const maxScore = computed(() => answers.value.length || 1)
const pct = computed(() => (totalScore.value / maxScore.value) * 100)

const cefr = computed(() => {
  const p = pct.value
  if (p >= 93) return 'C2'
  if (p >= 80) return 'C1'
  if (p >= 68) return 'B2'
  if (p >= 50) return 'B1'
  if (p >= 30) return 'A2'
  return 'A1'
})

const cefrDesc = {
  listening: {
    A1: '入门 · 能听懂语速极慢、发音清晰的日常问候和简单指令',
    A2: '初级 · 能听懂日常生活、购物、问路等简单对话的核心意思',
    B1: '中级 · 能听懂熟悉话题的清晰标准语，如工作、学习、广播要点',
    B2: '中高级 · 能听懂大部分演讲、影视对白、新闻，跟上正常语速讨论',
    C1: '高级 · 能轻松理解长演讲、隐含含义、快速口语及专业内容',
    C2: '精通 · 几乎等同于母语者，能听懂方言、俚语、密集语速的一切内容'
  },
  speaking: {
    A1: '入门 · 能用简单词句自我介绍、问好，表达基本需求',
    A2: '初级 · 能就熟悉话题进行简短问答，如购物、点餐、问路',
    B1: '中级 · 能连贯描述经历、观点，应对旅行中的常见情境',
    B2: '中高级 · 能与母语者自然交流，就熟悉话题流利表达并论证',
    C1: '高级 · 能流利、自发地表达，灵活用于社交、学术、职场',
    C2: '精通 · 几乎等同母语者，表达精准、语域得当、驾驭复杂话题'
  },
  vocabulary: {
    A1: '入门 · 约 700-800 词，掌握最基础的日常词汇',
    A2: '初级 · 约 1600-1700 词，覆盖日常生活常见话题',
    B1: '中级 · 约 3500-4500 词，达到高中/CET-4 水平',
    B2: '中高级 · 约 5500-6000 词，达到 CET-6 水平',
    C1: '高级 · 约 8000-10000 词，能应对学术与职场场景',
    C2: '精通 · 约 12000+ 词，接近母语者词汇量'
  }
}

const levelLabel = { A1: '入门级', A2: '初级', B1: '中级', B2: '中高级', C1: '高级', C2: '精通级' }
const currentDesc = computed(() => (cefrDesc[type.value] || cefrDesc.vocabulary)[cefr.value])

// 词汇量最终估算（取动态区间的中间值，并对齐 CEFR 区间）
const vocabEstimate = computed(() => {
  if (type.value !== 'vocabulary') return null
  const mid = Math.round((vocabRange.value[0] + vocabRange.value[1]) / 2)
  return mid
})

const suggestions = computed(() => {
  const c = cefr.value
  const t = type.value
  const base = {
    A1: {
      listening: ['从慢速英语开始，每天听 10 分钟。', '先练数字、时间、地点等基础信息抓取。', '配合精听：一句话反复听，直到能写下每个词。'],
      speaking: ['每天大声朗读 5 个简单句，模仿发音和语调。', '用英语描述你看到的日常物品。', '不要怕犯错，先追求"开口"，再追求"准确"。'],
      vocabulary: ['优先掌握 700 个高频生活词（食物、颜色、数字、家庭）。', '用"主题分类法"背词。', '每个新词配一个简单例句。']
    },
    A2: {
      listening: ['听短对话和播客简介，训练抓主旨的能力。', '关注连接词 but, because, so 后面的信息。', '尝试不看字幕看 5 分钟的英文 Vlog。'],
      speaking: ['练习用"因为…所以…"的逻辑组织两到三句话。', '和语伴或 AI 进行 2 分钟简单话题对话。', '录下自己的发音，对比母语者找差异。'],
      vocabulary: ['扩大到 1600 词（初中水平），加入动词短语。', '学习常用前缀后缀快速扩容。', '开始用生词造句，确保"会用"。']
    },
    B1: {
      listening: ['听 3-5 分钟的新闻或访谈，练习记笔记抓关键信息。', '训练对弱读、连读的辨识能力。', '尝试 TED-Ed 等科普类视频，适应不同口音。'],
      speaking: ['练习就一个话题说满 1 分钟，使用连接词。', '开始用定语从句、条件句让表达更丰富。', '找机会和母语者交流，适应真实对话节奏。'],
      vocabulary: ['目标 3500-4500 词（高中/CET-4 水平）。', '学习同义词辨析提升用词精准度。', '建立个人生词本，每周复习 3 次。']
    },
    B2: {
      listening: ['听原版电影/剧集（先英字后无字幕）。', '练习听学术讲座和访谈，抓论点和论据。', '泛听 + 精听结合。'],
      speaking: ['练习就抽象话题表达观点并论证。', '参加英语角或线上辩论，提升即兴表达能力。', '注重语调和重音。'],
      vocabulary: ['目标 5500-6000 词（CET-6 水平），加入学术和职场高频词。', '学习习语和固定搭配，让表达更地道。', '通过阅读英文原著和新闻积累词汇。']
    },
    C1: {
      listening: ['听 BBC、NPR 等新闻台，适应正式语体。', '尝试听学术讲座和辩论，理解隐含观点。', '挑战不同口音。'],
      speaking: ['练习即兴演讲 3-5 分钟，逻辑清晰、用词精准。', '学习使用修辞和类比。', '参与深度讨论。'],
      vocabulary: ['目标 8000-10000 词，覆盖专业领域术语。', '研读近义词的细微差别。', '阅读《经济学人》等刊物。']
    },
    C2: {
      listening: ['挑战无字幕观看各类原版内容。', '听学术会议和辩论，捕捉潜台词。', '尝试同声传译练习。'],
      speaking: ['练习专业演讲和谈判。', '学习地区性表达和文化梗。', '指导他人学习英语。'],
      vocabulary: ['词汇量已达母语者水平，重点在精准与风格。', '研读经典文学。', '尝试英语专业写作。']
    }
  }
  return base[c][t] || base.A1.listening
})

const recommendCourses = computed(() => {
  const map = {
    A1: [{ slug: 'daily-english', title: '日常口语入门' }, { slug: 'cet4-sprint', title: '四级基础词汇' }],
    A2: [{ slug: 'daily-english', title: '日常口语进阶' }, { slug: 'cet4-sprint', title: '四级核心词汇' }],
    B1: [{ slug: 'biz-speaking', title: '商务口语基础' }, { slug: 'ielts-listening', title: '雅思听力入门' }],
    B2: [{ slug: 'biz-speaking', title: '商务口语进阶' }, { slug: 'ielts-listening', title: '雅思听力强化' }],
    C1: [{ slug: 'ielts-listening', title: '雅思听力冲刺' }, { slug: 'advanced-writing', title: '学术写作' }],
    C2: [{ slug: 'advanced-writing', title: '学术写作精修' }, { slug: 'debate', title: '高阶思辨与辩论' }]
  }
  return map[cefr.value]
})

// 听力/口语用的题库
const BANK = { listening: LISTENING, speaking: SPEAKING }
</script>

<template>
  <div class="assessment-page">
    <nav class="assess-nav">
      <router-link class="brand" to="/">
        <span class="brand-mark">
          <svg viewBox="0 0 24 24" fill="none"><path d="M4 17V8a8 8 0 0 1 16 0v9" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/><path d="M4 17h16" stroke="#EE6A4B" stroke-width="2" stroke-linecap="round"/><path d="M9 17v-5a3 3 0 0 1 6 0v5" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/></svg>
        </span>
        <span class="brand-name">LinguaBridge</span>
      </router-link>
      <router-link class="back-link" to="/"><Icon name="arrow-left" size="sm" /> 返回首页</router-link>
    </nav>

    <!-- 介绍页 -->
    <div v-if="phase === 'intro'" class="assess-intro">
      <div class="intro-card panel">
        <div class="intro-icon" :style="{ background: meta.bg, color: meta.color }">
          <Icon :name="meta.icon" size="lg" />
        </div>
        <span class="tag" :style="{ background: meta.bg, color: meta.color }">{{ meta.tag }}</span>
        <h1>{{ meta.title }}</h1>
        <p class="intro-desc">{{ meta.desc }}</p>
        <div class="intro-info">
          <div class="info-item"><Icon name="layers" size="sm" /><span>{{ type === 'vocabulary' ? '图卡选择' : '分级题库' }}</span></div>
          <div class="info-item"><Icon name="target" size="sm" /><span>CEFR A1–C2 分级</span></div>
          <div class="info-item"><Icon name="spark" size="sm" /><span>个性化学习建议</span></div>
        </div>
        <div v-if="type === 'speaking'" class="tip">
          <Icon name="mic" size="sm" /> 需要授权麦克风权限，建议使用 Chrome 或 Edge
        </div>
        <div v-if="type === 'listening'" class="tip">
          <Icon name="play" size="sm" /> 请打开音响或戴上耳机
        </div>
        <button class="btn btn-coral btn-lg" @click="start">开始测评 <Icon name="arrow" /></button>
      </div>
    </div>

    <!-- 词汇：选测试类型 -->
    <div v-else-if="phase === 'select' && type === 'vocabulary'" class="assess-select">
      <div class="select-card panel">
        <h2>请选择你的学习阶段</h2>
        <p class="muted">测试结果仅用于学习参考</p>
        <div class="type-card type-kids" @click="startVocab('kids')">
          <div class="type-info">
            <h3>4-12 岁词汇量测试</h3>
            <p>幼儿 · 小学 · 初中</p>
          </div>
          <span class="type-btn">去测试 <Icon name="arrow" size="sm" /></span>
        </div>
        <div class="type-card type-adult" @click="startVocab('adult')">
          <div class="type-info">
            <h3>13 岁及以上词汇量测试</h3>
            <p>备考 · 职场 · 日常</p>
          </div>
          <span class="type-btn">去测试 <Icon name="arrow" size="sm" /></span>
        </div>
      </div>
    </div>

    <!-- 词汇：预热环节 -->
    <div v-else-if="phase === 'warmup' && type === 'vocabulary'" class="assess-warmup">
      <div class="warmup-card panel">
        <div class="warmup-head">
          <span class="tag" style="background:var(--gold-soft);color:#98701E">预热环节</span>
          <span>{{ warmupIndex + 1 }} / {{ warmupBank.length }}</span>
        </div>
        <h2 class="warmup-word">{{ currentWarmup }}</h2>
        <p class="muted">你认识这个单词吗？</p>
        <div class="warmup-btns">
          <button class="w-btn know" @click="answerWarmup('know')">认识</button>
          <button class="w-btn unknown" @click="answerWarmup('unknown')">不认识</button>
        </div>
        <button class="w-btn unsure" @click="answerWarmup('unsure')">我不确定</button>
        <button class="skip-link" @click="skipWarmup">跳过预热环节，直接开始测试</button>
      </div>
    </div>

    <!-- 答题页 -->
    <div v-else-if="phase === 'quiz'" class="assess-quiz">
      <!-- 词汇：图卡形式 -->
      <div v-if="type === 'vocabulary'" class="vocab-quiz">
        <div class="vocab-top">
          <div class="range-box">
            预计词汇量：<b>{{ vocabRange[0].toLocaleString() }} ~ {{ vocabRange[1].toLocaleString() }}</b>
          </div>
          <label class="answer-toggle">
            <input type="checkbox" v-model="showAnswer" />
            <span>显示答案</span>
          </label>
        </div>
        <div class="vocab-center">
          <h2 class="vocab-word">{{ current.word }}</h2>
          <RingProgress :percent="progress" :size="90" :text="progress + '%'" sub="进度" />
        </div>
        <div class="vocab-options">
          <button
            v-for="(o, i) in current.options" :key="i"
            class="vocab-opt"
            :class="{ correct: showAnswer && i === current.correct, wrong: showAnswer && i !== current.correct && picking }"
            @click="pickVocabOption(i)"
          >
            <div class="opt-illust">{{ o.emoji }}</div>
            <div class="opt-label">{{ o.label }}</div>
          </button>
        </div>
        <button class="vocab-action no-answer" @click="pickNoAnswer">
          <span class="x-mark">✕</span> 没有正确答案
        </button>
        <button class="vocab-action dont-know" @click="pickDontKnow">
          <span class="face">😣</span> 不认识
        </button>
      </div>

      <!-- 听力 -->
      <div v-else-if="type === 'listening'" class="q-card panel">
        <div class="q-level">难度：{{ current.level }}</div>
        <button class="audio-btn" :class="{ playing }" @click="playAudio(current.audio)">
          <Icon :name="playing ? 'mic' : 'play'" /> {{ playing ? '正在播放…' : '播放音频' }}
        </button>
        <p class="audio-hint">可多次播放，听完后选择正确答案</p>
        <h3 class="q-text">{{ current.q }}</h3>
        <div class="opt-list">
          <button
            v-for="(o, i) in current.opts" :key="i" class="opt-item"
            :class="{ picked: picking, correct: picking && i === current.ans, wrong: picking && i !== current.ans }"
            @click="answerListening(i)"
          >{{ o }}</button>
        </div>
      </div>

      <!-- 口语 -->
      <div v-else class="q-card panel">
        <div class="q-level">难度：{{ current.level }} · 关键词：{{ current.keywords.join(', ') }}</div>
        <h3 class="q-text">{{ current.prompt }}</h3>
        <div class="speak-box">
          <button class="mic-btn" :class="{ recording }" @click="recording ? stopRecognition() : startRecognition()">
            <Icon name="mic" /> {{ recording ? '停止录音' : '点击说话' }}
          </button>
          <div class="transcript" v-if="transcript">
            <b>识别结果：</b>{{ transcript }}
          </div>
          <p class="speak-hint" v-else>点击上方按钮开始录音，说完后停止并提交</p>
        </div>
        <button class="btn btn-ink" :disabled="!transcript || picking" @click="submitSpeaking">
          提交回答 <Icon name="check" size="sm" />
        </button>
      </div>
    </div>

    <!-- 结果页 -->
    <div v-else class="assess-result">
      <div class="result-card panel">
        <div class="result-top">
          <RingProgress :percent="Math.round(pct)" :size="120" :text="cefr" sub="你的等级" />
          <div class="result-meta">
            <div class="eyebrow">{{ meta.tag }} · 测评报告</div>
            <h2>{{ levelLabel[cefr] }}</h2>
            <p class="muted">{{ currentDesc.split(' · ')[1] }}</p>
            <div class="score-detail">
              <span>答对 <b>{{ rawScore }}</b> / {{ maxScore }} 题</span>
              <span v-if="vocabEstimate">约 <b>{{ vocabEstimate.toLocaleString() }}</b> 词汇量</span>
            </div>
          </div>
        </div>
        <div class="section">
          <h3><Icon name="spark" size="sm" /> 针对你的学习建议</h3>
          <ul class="sugg-list">
            <li v-for="(s, i) in suggestions" :key="i"><Icon name="check" size="sm" :style="{ color: 'var(--teal)' }" /> {{ s }}</li>
          </ul>
        </div>
        <div class="section">
          <h3><Icon name="book" size="sm" /> 推荐课程</h3>
          <div class="rec-courses">
            <router-link v-for="c in recommendCourses" :key="c.slug" class="rec-card" :to="`/app/course/${c.slug}`">
              <Icon name="arrow" size="sm" /> {{ c.title }}
            </router-link>
          </div>
        </div>
        <div class="result-actions">
          <button class="btn btn-soft" @click="restart">重新测评</button>
          <router-link class="btn btn-coral" to="/app/dashboard">进入学习 <Icon name="arrow" size="sm" /></router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.assessment-page{min-height:100vh;background:var(--paper);padding-bottom:60px}
.assess-nav{height:72px;display:flex;align-items:center;justify-content:space-between;padding:0 40px}
.brand{display:flex;align-items:center;gap:10px}
.brand-mark{width:36px;height:36px;border-radius:11px;background:var(--ink);display:grid;place-items:center}
.brand-mark svg{width:22px;height:22px}
.brand-name{font-family:Georgia,serif;font-size:19px}
.back-link{display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--muted);font-weight:600}
.back-link:hover{color:var(--ink)}

/* intro */
.assess-intro{display:grid;place-items:center;padding:40px 20px}
.intro-card{max-width:520px;width:100%;text-align:center;padding:44px 36px}
.intro-icon{width:72px;height:72px;border-radius:20px;display:grid;place-items:center;margin:0 auto 18px}
.intro-card h1{font-size:26px;margin:10px 0 8px}
.intro-desc{color:var(--muted);font-size:14px;margin-bottom:24px}
.intro-info{display:flex;justify-content:center;gap:22px;margin-bottom:20px;flex-wrap:wrap}
.info-item{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--muted);font-weight:600}
.tip{display:inline-flex;align-items:center;gap:7px;background:var(--gold-soft);color:#98701E;font-size:12px;padding:8px 14px;border-radius:999px;margin-bottom:24px}

/* 词汇：选类型 */
.assess-select{display:grid;place-items:center;padding:40px 20px}
.select-card{max-width:480px;width:100%;padding:36px 28px}
.select-card h2{font-size:20px;margin-bottom:4px}
.select-card > p{font-size:12px;margin-bottom:24px}
.type-card{display:flex;align-items:center;justify-content:space-between;padding:20px 22px;border-radius:16px;margin-bottom:14px;cursor:pointer;transition:.2s}
.type-card:hover{transform:translateY(-2px)}
.type-kids{background:linear-gradient(135deg,var(--coral-soft),var(--paper-2))}
.type-adult{background:linear-gradient(135deg,var(--teal-soft),var(--paper-2))}
.type-info h3{font-size:16px;margin-bottom:4px}
.type-info p{font-size:12px;color:var(--muted)}
.type-btn{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:700;color:var(--coral-dark);background:#fff;padding:8px 16px;border-radius:999px}
.type-adult .type-btn{color:var(--ink-2)}

/* 词汇：预热 */
.assess-warmup{display:grid;place-items:center;padding:40px 20px}
.warmup-card{max-width:440px;width:100%;padding:40px 32px;text-align:center}
.warmup-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:30px}
.warmup-head span:last-child{font-size:12px;color:var(--muted)}
.warmup-word{font-family:Georgia,serif;font-size:42px;font-weight:700;margin-bottom:8px}
.warmup-card > p{font-size:13px;margin-bottom:28px}
.warmup-btns{display:flex;gap:12px;margin-bottom:12px}
.w-btn{flex:1;height:48px;border-radius:12px;font-size:14px;font-weight:700;transition:.15s}
.w-btn.know{background:var(--teal);color:#fff}
.w-btn.unknown{background:#fff;border:1.5px solid var(--line);color:var(--ink)}
.w-btn.unsure{width:100%;height:44px;background:var(--paper-2);border:1px solid var(--line);color:var(--muted);margin-bottom:16px}
.w-btn:hover{opacity:.88}
.skip-link{font-size:12px;color:var(--coral-dark);font-weight:600;text-decoration:underline}

/* 词汇：正式测试 */
.vocab-quiz{max-width:560px;margin:0 auto;padding:20px}
.vocab-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:24px;flex-wrap:wrap}
.range-box{flex:1;min-width:200px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 16px;font-size:13px;color:var(--muted)}
.range-box b{color:var(--ink);font-size:14px}
.answer-toggle{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);cursor:pointer;white-space:nowrap}
.answer-toggle input{width:16px;height:16px;accent-color:var(--coral)}
.vocab-center{text-align:center;margin-bottom:28px}
.vocab-word{font-family:Georgia,serif;font-size:48px;font-weight:700;margin-bottom:16px}
.vocab-center .ring{margin:0 auto}
.vocab-options{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}
.vocab-opt{background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:18px 12px;text-align:center;transition:.15s}
.vocab-opt:hover{border-color:var(--coral);transform:translateY(-2px)}
.vocab-opt.correct{border-color:var(--teal);background:var(--teal-soft)}
.vocab-opt.wrong{opacity:.4}
.opt-illust{font-size:48px;margin-bottom:8px;line-height:1}
.opt-label{font-size:13px;font-weight:600;color:var(--ink)}
.vocab-action{width:100%;height:48px;border-radius:12px;font-size:14px;font-weight:600;display:flex;align-items:center;justify-content:center;gap:8px;margin-bottom:10px;transition:.15s}
.vocab-action.no-answer{background:#fff;border:1.5px solid var(--line);color:var(--ink)}
.vocab-action.no-answer:hover{border-color:var(--coral)}
.vocab-action.dont-know{background:var(--paper-2);border:1px solid var(--line);color:var(--muted)}
.x-mark{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--line-2);color:var(--ink);font-size:12px}
.face{font-size:16px}

/* 听力/口语通用 */
.assess-quiz{max-width:720px;margin:0 auto;padding:20px}
.quiz-head{display:flex;align-items:flex-end;justify-content:space-between;margin-bottom:22px;gap:20px;flex-wrap:wrap}
.q-level{font-size:11px;font-weight:700;color:var(--coral);letter-spacing:.08em;margin-bottom:14px}
.q-text{font-size:17px;margin-bottom:18px;line-height:1.5}
.audio-btn{display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 20px;border-radius:999px;background:var(--teal);color:#fff;font-weight:700;font-size:13.5px;box-shadow:0 8px 18px rgba(29,156,138,.25);margin-bottom:8px}
.audio-btn.playing{background:var(--coral)}
.audio-hint{font-size:12px;color:var(--muted);margin-bottom:20px}
.opt-list{display:flex;flex-direction:column;gap:11px}
.opt-item{text-align:left;padding:15px 18px;border:1.5px solid var(--line);border-radius:14px;background:#fff;font-size:14.5px;transition:.15s;font-weight:500}
.opt-item:hover:not(.picked){border-color:var(--coral);background:var(--coral-soft)}
.opt-item.correct{border-color:var(--teal);background:var(--teal-soft);color:var(--teal-dark)}
.opt-item.wrong{opacity:.45}
.speak-box{background:var(--paper-2);border:1px solid var(--line);border-radius:16px;padding:24px;text-align:center;margin-bottom:18px}
.mic-btn{display:inline-flex;align-items:center;gap:10px;height:52px;padding:0 26px;border-radius:999px;background:var(--coral);color:#fff;font-weight:700;font-size:14px;box-shadow:0 8px 20px rgba(238,106,75,.25)}
.mic-btn.recording{background:var(--ink);animation:pulse 1.2s infinite}
@keyframes pulse{0%,100%{box-shadow:0 8px 20px rgba(18,38,58,.16)}50%{box-shadow:0 8px 30px rgba(18,38,58,.32)}}
.transcript{margin-top:16px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-size:13.5px;text-align:left;line-height:1.6}
.transcript b{color:var(--coral-dark)}
.speak-hint{font-size:12.5px;color:var(--muted);margin-top:14px}

/* result */
.assess-result{max-width:680px;margin:0 auto;padding:20px}
.result-card{padding:36px}
.result-top{display:flex;align-items:center;gap:30px;margin-bottom:28px;flex-wrap:wrap}
.result-meta{flex:1;min-width:220px}
.result-meta h2{font-size:22px;margin:6px 0 4px}
.score-detail{display:flex;gap:20px;margin-top:14px;font-size:13px;color:var(--muted);flex-wrap:wrap}
.score-detail b{color:var(--ink);font-size:16px}
.section{border-top:1px solid var(--line);padding-top:22px;margin-top:22px}
.section h3{font-size:15px;margin-bottom:14px;display:flex;align-items:center;gap:8px}
.sugg-list{list-style:none;display:flex;flex-direction:column;gap:11px}
.sugg-list li{display:flex;gap:10px;font-size:13.5px;line-height:1.6;color:var(--ink-2)}
.rec-courses{display:flex;gap:12px;flex-wrap:wrap}
.rec-card{display:inline-flex;align-items:center;gap:8px;padding:11px 16px;border:1px solid var(--line);border-radius:12px;background:#fff;font-size:13px;font-weight:600;color:var(--ink)}
.rec-card:hover{border-color:var(--coral);color:var(--coral-dark)}
.result-actions{display:flex;gap:12px;margin-top:28px;flex-wrap:wrap}
</style>
