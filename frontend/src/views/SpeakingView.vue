<!--
  文件：SpeakingView.vue
  职责：口语跟读练习页，支持示范朗读（TTS 调速）、语音识别录音评分、无 ASR 时自评打分，展示练习数据与最近记录
  路由：/app/speaking
  关键区块：页面头部、练习句库列表、跟读练习区（听示范/录音/计时/评分）、右侧练习数据与最近记录
-->
<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { get, post } from '../api/client'
import Icon from '../components/Icon.vue'

// ---- 浏览器能力检测（语音识别 ASR / 语音合成 TTS） ----
const SpeechRecognitionCtor = window.SpeechRecognition || window.webkitSpeechRecognition
const asrSupported = !!SpeechRecognitionCtor
const ttsSupported = typeof window.speechSynthesis !== 'undefined' && typeof window.SpeechSynthesisUtterance !== 'undefined'

const sentences = ref([])
const stats = ref(null)
const selectedId = ref(null)
const loading = ref(true)
const error = ref('')
const pageError = ref('')

const recording = ref(false)
const submitting = ref(false)
const elapsed = ref(0)
const transcript = ref('')
const interim = ref('')
const result = ref(null)

let recog = null
let timer = null
let startedAt = 0
let stopRequested = false

// ---- 统计计算（平均分 / 计时文本 / 序号） ----
const selected = computed(() => sentences.value.find((s) => s.id === selectedId.value) || sentences.value[0] || null)

const avgScore = computed(() => Math.round(stats.value?.avgScore ?? 0))

const timerText = computed(() => {
  const s = elapsed.value
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
})

const selectedIndex = computed(() => Math.max(0, sentences.value.findIndex((s) => s.id === selected.value?.id)))

// ---- 展示辅助：分数档位 / 时间格式化 ----
function scoreTone(score) {
  const n = Number(score) || 0
  if (n >= 85) return 'teal'
  if (n >= 70) return 'gold'
  return 'coral'
}

function scoreClass(score) {
  return `grade-${scoreTone(score)}`
}

function fmtTime(value) {
  if (!value) return ''
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return String(value)
  const pad = (n) => String(n).padStart(2, '0')
  const hm = `${pad(d.getHours())}:${pad(d.getMinutes())}`
  if (d.toDateString() === new Date().toDateString()) return hm
  return `${d.getMonth() + 1}-${pad(d.getDate())} ${hm}`
}

function recentText(attempt) {
  if (attempt.text) return attempt.text
  const s = sentences.value.find((item) => item.id === attempt.sentenceId)
  return s ? s.text : '练习句'
}

function clearTimer() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

// ---- 数据获取：句库 + 练习统计 ----
async function load() {
  loading.value = true
  error.value = ''
  try {
    const [list, state] = await Promise.all([get('/speaking/sentences'), get('/speaking/state')])
    sentences.value = list || []
    stats.value = state
    selectedId.value = sentences.value[0]?.id ?? null
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)

// ---- 示范朗读（TTS 倍速） ----
const RATES = [0.5, 0.75, 1, 1.25, 1.5]
const rate = ref(0.75)

function rateLabel(r) {
  return `${r}x`
}

function listen() {
  if (!ttsSupported || !selected.value) return
  window.speechSynthesis.cancel()
  const utter = new window.SpeechSynthesisUtterance(selected.value.text)
  utter.lang = 'en-US'
  utter.rate = rate.value
  window.speechSynthesis.speak(utter)
}

function resetAttempt() {
  clearTimer()
  if (recog) {
    try { recog.abort() } catch { /* 忽略浏览器差异 */ }
    recog = null
  }
  recording.value = false
  stopRequested = false
  elapsed.value = 0
  transcript.value = ''
  interim.value = ''
  pageError.value = ''
}

function selectSentence(sentence) {
  if (recording.value || submitting.value) return
  if (sentence.id === selectedId.value) return
  selectedId.value = sentence.id
  result.value = null
  resetAttempt()
}

// ---- 录音与语音识别 ----
function startRecording() {
  if (!asrSupported || recording.value || submitting.value || !selected.value) return
  pageError.value = ''
  result.value = null
  transcript.value = ''
  interim.value = ''
  elapsed.value = 0
  stopRequested = false

  try {
    recog = new SpeechRecognitionCtor()
  } catch {
    pageError.value = '当前浏览器无法启动语音识别，可对照原文自评。'
    return
  }

  recog.lang = 'en-US'
  recog.interimResults = true
  recog.continuous = true

  recog.onresult = (event) => {
    let finalText = ''
    let pending = ''
    for (let i = event.resultIndex; i < event.results.length; i += 1) {
      const item = event.results[i]
      if (item.isFinal) finalText += item[0].transcript
      else pending += item[0].transcript
    }
    if (finalText) {
      transcript.value = `${transcript.value} ${finalText}`.replace(/\s+/g, ' ').trim()
    }
    interim.value = pending
  }

  recog.onerror = (event) => {
    pageError.value = event.error === 'not-allowed'
      ? '麦克风权限被拒绝，请在浏览器设置中允许后重试。'
      : `语音识别出错（${event.error || 'unknown'}），可改用下方自评。`
  }

  recog.onend = () => {
    recording.value = false
    clearTimer()
    interim.value = ''
    if (stopRequested) {
      elapsed.value = Math.max(1, Math.round((Date.now() - startedAt) / 1000))
      submitTranscript()
    }
  }

  try {
    recog.start()
  } catch {
    pageError.value = '麦克风启动失败，请检查设备或改用下方自评。'
    recog = null
    return
  }

  recording.value = true
  startedAt = Date.now()
  timer = setInterval(() => {
    elapsed.value = Math.floor((Date.now() - startedAt) / 1000)
  }, 1000)
}

function stopRecording() {
  if (!recording.value || !recog) return
  stopRequested = true
  try {
    recog.stop()
  } catch {
    recording.value = false
    clearTimer()
    elapsed.value = Math.max(1, Math.round((Date.now() - startedAt) / 1000))
    submitTranscript()
  }
}

// ---- 提交评分（ASR 识别稿 / 自评分数） ----
function applyResult(r) {
  result.value = r.attempt
  if (r.stats) stats.value = r.stats
}

async function submitTranscript() {
  if (submitting.value || !selected.value) return
  const text = transcript.value.trim()
  if (!text) {
    pageError.value = '没有识别到语音内容，请重新录音，或使用下方自评。'
    return
  }
  submitting.value = true
  pageError.value = ''
  try {
    const r = await post('/speaking/attempts', {
      sentenceId: selected.value.id,
      transcript: text,
      seconds: Math.max(1, elapsed.value)
    })
    applyResult(r)
  } catch (e) {
    pageError.value = e.message
  } finally {
    submitting.value = false
  }
}

async function submitSelf(score) {
  if (submitting.value || !selected.value) return
  submitting.value = true
  pageError.value = ''
  try {
    const r = await post('/speaking/attempts', {
      sentenceId: selected.value.id,
      transcript: '',
      seconds: Math.max(1, elapsed.value),
      selfScore: score
    })
    applyResult(r)
  } catch (e) {
    pageError.value = e.message
  } finally {
    submitting.value = false
  }
}

function retry() {
  result.value = null
  resetAttempt()
}

onUnmounted(() => {
  clearTimer()
  if (recog) {
    try { recog.abort() } catch { /* 忽略浏览器差异 */ }
    recog = null
  }
  if (ttsSupported) window.speechSynthesis.cancel()
})
</script>

<template>
  <section class="view speaking-view">
    <div class="page-head speaking-page-head">
      <div>
        <div class="eyebrow">SPEAKING STUDIO</div>
        <h1>开口说，<b>让声音落地。</b></h1>
        <div class="sub">一句一句跟读，听清、读准、说顺，让英语真正从嘴里长出来。</div>
      </div>
      <div class="head-actions">
        <span class="pill"><Icon name="mic" size="sm" /> 平均分 <b style="font-family:Georgia,serif">{{ avgScore }}</b></span>
      </div>
    </div>

    <div v-if="pageError" class="form-alert">{{ pageError }}</div>

    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b>
      <p>{{ error }}</p>
    </div>
    <div v-else-if="!sentences.length" class="state-block">
      <div class="state-ic"><Icon name="spark" /></div>
      <b>还没有练习句</b>
      <p>题库正在准备中，稍后再来开口练习吧。</p>
    </div>

    <div v-else class="sp-layout">
      <!-- ===== 左列：练习句库 + 跟读练习区 ===== -->
      <div class="sp-main">
        <div class="panel sp-list">
          <div class="sp-list-head">
            <h3>练习句库</h3>
            <span class="meta">共 {{ sentences.length }} 句 · 点击切换</span>
          </div>
          <button
            v-for="(s, i) in sentences" :key="s.id" class="sp-sent" type="button"
            :class="{ active: s.id === selected?.id }" @click="selectSentence(s)"
          >
            <span class="no">{{ String(i + 1).padStart(2, '0') }}</span>
            <span class="copy">
              <span class="en">{{ s.text }}</span>
              <span class="cn">{{ s.cn }}</span>
              <span class="tags">
                <span class="sp-mini-tag focus">{{ s.focus }}</span>
                <span class="sp-mini-tag">{{ s.level }}</span>
                <span class="sp-mini-tag">{{ s.duration }}s</span>
              </span>
            </span>
          </button>
        </div>

        <div v-if="selected" class="panel sp-practice">
          <div class="sp-practice-top">
            <div class="eyebrow">PRACTICE · {{ String(selectedIndex + 1).padStart(2, '0') }}</div>
            <div class="tags" style="display:flex;gap:5px">
              <span class="sp-mini-tag focus">{{ selected.focus }}</span>
              <span class="sp-mini-tag">{{ selected.level }}</span>
            </div>
          </div>

          <div class="sp-target">
            <div class="en">{{ selected.text }}</div>
            <div class="cn">{{ selected.cn }}</div>
            <div v-if="selected.tip" class="sp-tip"><Icon name="spark" />{{ selected.tip }}</div>
          </div>

          <div class="sp-controls">
            <button class="btn btn-soft" type="button" :disabled="!ttsSupported" @click="listen">
              <Icon name="play" size="sm" /> 听示范
            </button>
            <label class="sp-rate" title="调整示范朗读的语速">
              语速
              <select v-model.number="rate" :disabled="!ttsSupported">
                <option v-for="r in RATES" :key="r" :value="r">{{ rateLabel(r) }}</option>
              </select>
            </label>
            <button
              v-if="asrSupported" class="btn" :class="recording ? 'btn-coral' : 'btn-ink'" type="button"
              :disabled="submitting" @click="recording ? stopRecording() : startRecording()"
            >
              <Icon name="mic" size="sm" /> {{ recording ? '结束录音' : '开始录音' }}
            </button>
            <div class="sp-timer">
              <span v-if="recording" class="sp-rec-dot"></span>
              <span>{{ timerText }}</span>
              <span v-if="submitting" class="muted" style="font-size:10px">评分中…</span>
            </div>
          </div>

          <div v-if="asrSupported" class="sp-transcript">
            <template v-if="transcript || interim">{{ transcript }} <span class="interim">{{ interim }}</span></template>
            <span v-else class="ph">点击「开始录音」后，识别到的英文会实时出现在这里。</span>
          </div>

          <div v-if="!asrSupported" class="sp-fallback">
            <p>当前浏览器不支持语音识别，可对照原文自评。选择最接近你本次朗读状态的评价即可。</p>
            <div class="sp-self-actions">
              <button class="btn sp-rate-teal" type="button" :disabled="submitting" @click="submitSelf(90)">流畅</button>
              <button class="btn sp-rate-gold" type="button" :disabled="submitting" @click="submitSelf(70)">一般</button>
              <button class="btn sp-rate-coral" type="button" :disabled="submitting" @click="submitSelf(50)">吃力</button>
              <button class="btn btn-soft" type="button" :disabled="submitting" @click="submitSelf(30)">未完成</button>
            </div>
          </div>

          <div v-if="result" class="sp-result">
            <div class="sp-result-head">
              <div class="sp-score" :class="scoreClass(result.score)">
                {{ Math.round(result.score) }}<span>分</span>
              </div>
              <div class="sp-result-info">
                <span class="sp-source" :class="{ self: result.source === 'self' }">{{ result.source === 'asr' ? 'AI 识别' : '自评' }}</span>
                <div class="s">{{ result.seconds }} 秒 · {{ fmtTime(result.createdAt) }}</div>
              </div>
              <button class="btn btn-soft sp-retry" type="button" @click="retry">重练</button>
            </div>
            <ul v-if="result.feedback?.length" class="sp-feedback">
              <li v-for="(f, i) in result.feedback" :key="i" :class="f.type">
                <Icon :name="f.type === 'ok' ? 'check' : 'shield'" size="sm" />
                <span>{{ f.text }}</span>
              </li>
            </ul>
          </div>
        </div>
      </div>

      <!-- ===== 右列：练习数据 / 最近记录 / 小贴士 ===== -->
      <aside class="sp-side">
        <div class="panel">
          <div class="panel-head"><h3>练习数据</h3><span class="meta">实时更新</span></div>
          <div class="sp-stats">
            <div class="sp-stat"><div class="k">累计练习</div><div class="v">{{ stats?.totalAttempts ?? 0 }}<small>次</small></div></div>
            <div class="sp-stat"><div class="k">平均分</div><div class="v" :class="scoreClass(avgScore)">{{ avgScore }}</div></div>
            <div class="sp-stat"><div class="k">最高分</div><div class="v" :class="scoreClass(stats?.bestScore)">{{ Math.round(stats?.bestScore ?? 0) }}</div></div>
            <div class="sp-stat"><div class="k">今日次数</div><div class="v">{{ stats?.today?.attempts ?? 0 }}<small>次</small></div></div>
          </div>
        </div>

        <div class="panel">
          <div class="panel-head"><h3>最近记录</h3><span class="meta">{{ stats?.recent?.length ?? 0 }} 条</span></div>
          <div v-if="!stats?.recent?.length" class="sp-recent-empty">还没有练习记录，开口读第一句吧。</div>
          <div v-else>
            <div v-for="a in stats.recent" :key="a.id" class="sp-recent-item">
              <span class="t" :title="recentText(a)">{{ recentText(a) }}</span>
              <b :class="scoreClass(a.score)">{{ Math.round(a.score) }}</b>
              <span class="d">{{ fmtTime(a.createdAt) }}</span>
            </div>
          </div>
        </div>

        <div class="sp-side-tip">
          <Icon name="mic" size="lg" />
          <div>
            <b>跟读小提示</b>
            <p>先听示范抓节奏，再开口。不必追求一次满分，稳定比爆发更重要。</p>
          </div>
        </div>
      </aside>
    </div>
  </section>
</template>
