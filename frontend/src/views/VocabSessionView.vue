<!--
  文件：VocabSessionView.vue
  职责：背单词学习会话页（选择题式闪卡），支持新学/复习模式、发音播放、记忆法与详情弹窗、结算与中途提交
  路由：/app/vocab/session（query: mode=learn|review）
  关键区块：顶部进度条、选择题单词卡、结算卡、单词详情弹窗
-->
<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { get, post } from '../api/client'
import Icon from '../components/Icon.vue'

const route = useRoute()
const router = useRouter()
const mode = ref(route.query.mode === 'review' ? 'review' : 'learn')

const loading = ref(true)
const error = ref('')
const words = ref([])
const idx = ref(0)
const answered = ref(null)
const mnemonicOpen = ref(false)
const detailOpen = ref(false)
const detailTab = ref('colloc')
const results = ref([])
const startTime = ref(Date.now())
const finishing = ref(false)
const summary = ref(null)
const pageError = ref('')
const speaking = ref('')

// ---- 统计计算（进度 / 正确率 / 用时） ----
const current = computed(() => words.value[idx.value] || null)

const progressPct = computed(() => {
  if (!words.value.length) return 0
  return Math.round((idx.value / words.value.length) * 100)
})

const knownCount = computed(() => results.value.filter((r) => r.known).length)

const accuracyPct = computed(() => {
  if (!results.value.length) return 0
  return Math.round((knownCount.value / results.value.length) * 100)
})

const modeLabel = computed(() => (mode.value === 'review' ? '到期复习' : '今日新学'))

const isLast = computed(() => idx.value + 1 >= words.value.length)

const detailTabs = computed(() => {
  const tabs = []
  if (current.value?.colloc?.length) tabs.push({ key: 'colloc', label: '词组搭配' })
  if (current.value?.mnemonic) tabs.push({ key: 'memory', label: '记忆法' })
  tabs.push({ key: 'en', label: '英文释义' })
  return tabs
})

const elapsedSeconds = computed(() => Math.round((Date.now() - startTime.value) / 1000))

function elapsedText() {
  const s = elapsedSeconds.value
  return s >= 60 ? `${Math.floor(s / 60)} 分 ${s % 60} 秒` : `${s} 秒`
}

// ---- 发音播放（有道音频 + 浏览器 TTS 兜底） ----
let audioEl = null
let audioTimer = null
let clickTimer = null

function stopAudio() {
  if (audioTimer) {
    clearTimeout(audioTimer)
    audioTimer = null
  }
  if (audioEl) {
    audioEl.pause()
    audioEl = null
  }
  if (window.speechSynthesis) window.speechSynthesis.cancel()
  speaking.value = ''
}

function fallbackSpeech(text, type) {
  if (!window.speechSynthesis) return
  const utter = new SpeechSynthesisUtterance(text)
  utter.lang = type === 'uk' ? 'en-GB' : 'en-US'
  utter.rate = 0.92
  speaking.value = type
  utter.onend = () => {
    if (speaking.value === type) speaking.value = ''
  }
  utter.onerror = () => {
    speaking.value = ''
  }
  window.speechSynthesis.speak(utter)
}

function playWord(type = 'us', text = null) {
  const word = text || current.value?.word
  if (!word) return
  stopAudio()
  const el = new Audio(`https://dict.youdao.com/dictvoice?audio=${encodeURIComponent(word)}&type=${type === 'uk' ? 1 : 2}`)
  audioEl = el
  speaking.value = type
  el.addEventListener('ended', () => {
    if (audioEl === el) {
      audioEl = null
      speaking.value = ''
    }
  })
  el.addEventListener('error', () => {
    if (audioEl === el) {
      audioEl = null
      fallbackSpeech(word, type)
    }
  })
  el.play().catch(() => {
    if (audioEl === el) {
      audioEl = null
      fallbackSpeech(word, type)
    }
  })
  audioTimer = setTimeout(() => {
    if (audioEl === el) {
      el.pause()
      audioEl = null
      speaking.value = ''
    }
  }, 8000)
}

// ---- 数据获取：加载本轮单词 ----
async function loadSession() {
  loading.value = true
  error.value = ''
  pageError.value = ''
  summary.value = null
  words.value = []
  idx.value = 0
  answered.value = null
  mnemonicOpen.value = false
  detailOpen.value = false
  results.value = []
  try {
    words.value = await get(`/vocab/session?mode=${mode.value}`)
    startTime.value = Date.now()
    if (words.value.length) playWord('us', words.value[0].word)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(loadSession)

onBeforeUnmount(() => {
  stopAudio()
  if (clickTimer) clearTimeout(clickTimer)
})

watch(() => route.query.mode, (m) => {
  mode.value = m === 'review' ? 'review' : 'learn'
  loadSession()
})

// ---- 单词卡交互：单击记忆法 / 双击详情 ----
function onWordClick() {
  if (clickTimer) return
  clickTimer = setTimeout(() => {
    clickTimer = null
    mnemonicOpen.value = !mnemonicOpen.value
  }, 250)
}

function onWordDblClick() {
  if (clickTimer) {
    clearTimeout(clickTimer)
    clickTimer = null
  }
  mnemonicOpen.value = false
  detailTab.value = current.value?.colloc?.length ? 'colloc' : (current.value?.mnemonic ? 'memory' : 'en')
  detailOpen.value = true
}

// ---- 答题与推进 ----
function choose(option) {
  if (!current.value || answered.value) return
  answered.value = option
  results.value.push({ wordId: current.value.id, known: !!option.correct })
}

function optionClass(option) {
  if (!answered.value) return ''
  if (option.correct) return 'is-correct'
  if (option === answered.value) return 'is-wrong'
  return 'is-dim'
}

function advance() {
  stopAudio()
  detailOpen.value = false
  mnemonicOpen.value = false
  answered.value = null
  if (isLast.value) {
    finish()
    return
  }
  idx.value += 1
  playWord('us', current.value.word)
}

// ---- 结算提交 ----
async function finish() {
  if (finishing.value) return
  finishing.value = true
  try {
    summary.value = await post('/vocab/session/finish', {
      mode: mode.value,
      seconds: elapsedSeconds.value,
      results: results.value
    })
  } catch (e) {
    pageError.value = e.message
  } finally {
    finishing.value = false
  }
}

function backToVocab() {
  router.push('/app/vocab')
}

// 中途离开时把已作答的部分提交掉，避免学习记录与 XP 丢失
async function leaveSession() {
  if (finishing.value) return
  stopAudio()
  if (results.value.length && !summary.value) {
    finishing.value = true
    try {
      await post('/vocab/session/finish', {
        mode: mode.value,
        seconds: elapsedSeconds.value,
        results: results.value
      })
    } catch {
      // 返回词书优先，提交失败不阻塞
    } finally {
      finishing.value = false
    }
  }
  backToVocab()
}
</script>

<template>
  <section class="view">
    <div class="vocab-session">
      <!-- ===== 顶部：返回与进度条 ===== -->
      <div class="session-top">
        <button class="session-back" type="button" @click="leaveSession"><Icon name="arrow-left" size="sm" /> 返回词书</button>
        <div class="session-progress">
          <div class="session-track"><span :style="{ width: (summary ? 100 : progressPct) + '%' }"></span></div>
          <b>{{ summary ? `${words.length} / ${words.length}` : `${idx} / ${words.length}` }}</b>
        </div>
        <div class="session-meta">
          <span v-if="results.length">正确率 {{ accuracyPct }}%</span>
          <span class="session-mode">{{ modeLabel }}</span>
        </div>
      </div>

      <div v-if="pageError" class="form-alert">{{ pageError }}</div>

      <!-- ===== 学习舞台（加载/空态/结算/答题卡） ===== -->
      <div class="session-stage">
        <div v-if="loading" class="state-block loading">加载中…</div>

        <div v-else-if="error" class="state-block">
          <div class="state-ic"><Icon name="shield" /></div>
          <b>加载失败</b><p>{{ error }}</p>
          <button class="btn btn-ink" @click="backToVocab">返回词书</button>
        </div>

        <div v-else-if="!words.length" class="state-block">
          <div class="state-ic"><Icon name="spark" /></div>
          <b>今天没有可学的词</b>
          <p>{{ mode === 'review' ? '暂时没有到期的复习词，去新学几个吧。' : '当前词书的新词已经学完或已达今日目标。' }}</p>
          <button class="btn btn-ink" @click="backToVocab">返回词书</button>
        </div>

        <!-- ===== 结算卡 ===== -->
        <div v-else-if="summary" class="summary-card">
          <div class="summary-icon"><Icon name="check" /></div>
          <div class="eyebrow">SESSION COMPLETE</div>
          <h2>本轮完成，漂亮。</h2>
          <p class="summary-sub">{{ modeLabel }} · {{ words.length }} 词 · 用时 {{ elapsedText() }}</p>
          <div class="summary-grid">
            <div class="summary-stat"><b>+{{ summary.xpGained }}</b><span>获得 XP</span></div>
            <div class="summary-stat"><b>{{ accuracyPct }}%</b><span>正确率</span></div>
            <div class="summary-stat"><b>{{ knownCount }}</b><span>认识</span></div>
            <div class="summary-stat"><b>{{ results.length - knownCount }}</b><span>待巩固</span></div>
          </div>
          <div class="summary-actions">
            <button class="btn btn-ink" @click="backToVocab">返回词书</button>
            <router-link class="btn btn-soft" :to="{ path: '/app/vocab/session', query: { mode: mode === 'learn' ? 'review' : 'learn' } }" replace>
              {{ mode === 'learn' ? '去复习到期词' : '再学一组新词' }}
            </router-link>
          </div>
        </div>

        <!-- ===== 选择题式单词卡 ===== -->
        <div v-else-if="current" class="choice-card">
          <div class="cc-head">
            <span class="cc-index">{{ String(idx + 1).padStart(2, '0') }} / {{ String(words.length).padStart(2, '0') }}</span>
            <span class="cc-hint">单击单词看记忆法 · 双击看详情</span>
          </div>

          <div class="cc-word-box">
            <div class="cc-word" title="单击看记忆法，双击看详情" @click="onWordClick" @dblclick="onWordDblClick">{{ current.word }}</div>
            <div v-if="current.ipa" class="cc-ipa">{{ current.ipa }}</div>
            <div class="cc-audio">
              <button type="button" class="cc-audio-btn" :class="{ active: speaking === 'us' }" @click="playWord('us')">美音</button>
              <button type="button" class="cc-audio-btn" :class="{ active: speaking === 'uk' }" @click="playWord('uk')">英音</button>
            </div>
            <div v-if="mnemonicOpen" class="cc-mnemonic">
              {{ current.mnemonic || '这个单词暂无记忆提示，双击可查看详细释义。' }}
            </div>
          </div>

          <div class="cc-options">
            <button
              v-for="(option, i) in current.options" :key="i" type="button" class="cc-option"
              :class="optionClass(option)" :disabled="!!answered" @click="choose(option)"
            >
              <span v-if="option.pos" class="cc-pos">{{ option.pos }}</span>
              <span class="cc-meaning">{{ option.meaning }}</span>
            </button>
          </div>

          <div v-if="answered && !answered.correct" class="cc-example">
            <p class="en">{{ current.example || current.en || '暂无例句' }}</p>
            <p v-if="current.cn" class="cn">{{ current.cn }}</p>
          </div>

          <div v-if="answered" class="cc-actions">
            <span class="cc-result" :class="answered.correct ? 'ok' : 'bad'">
              {{ answered.correct ? '答对了' : '答错了，正确答案已标出' }}
            </span>
            <button class="btn btn-ink" @click="advance">{{ isLast ? '查看结果' : '下一个单词' }}</button>
          </div>
        </div>

        <div v-else-if="finishing" class="state-block loading">正在结算…</div>
      </div>
    </div>

    <!-- ===== 单词详情弹窗（双击单词打开） ===== -->
    <div v-if="detailOpen && current" class="wd-mask" @click.self="detailOpen = false">
      <div class="wd-modal">
        <button class="wd-close" type="button" @click="detailOpen = false">×</button>
        <div class="wd-top">
          <div class="wd-word">{{ current.word }}</div>
          <div class="wd-sub">
            <span v-if="current.ipa">{{ current.ipa }}</span>
            <span v-if="current.pos" class="wd-pos">{{ current.pos }}</span>
          </div>
          <button class="wd-audio" type="button" @click="playWord('us')">美音</button>
          <button class="wd-audio" type="button" @click="playWord('uk')">英音</button>
        </div>
        <div class="wd-body">
          <div class="wd-def">{{ current.meaning }}<span v-if="current.en">{{ current.en }}</span></div>
          <div v-if="current.example" class="wd-example">
            <p class="en">{{ current.example }}</p>
            <p v-if="current.cn" class="cn">{{ current.cn }}</p>
          </div>
          <div class="wd-tabs">
            <button
              v-for="t in detailTabs" :key="t.key" type="button" class="wd-tab"
              :class="{ active: detailTab === t.key }" @click="detailTab = t.key"
            >{{ t.label }}</button>
          </div>
          <div class="wd-panel">
            <template v-if="detailTab === 'colloc'">
              <p v-if="!current.colloc?.length" class="wd-muted">暂无词组搭配</p>
              <div v-else class="wd-colloc">
                <span v-for="c in current.colloc" :key="c">{{ c }}</span>
              </div>
            </template>
            <template v-else-if="detailTab === 'memory'">
              <p class="wd-mnemonic">{{ current.mnemonic || '暂无记忆法' }}</p>
            </template>
            <template v-else>
              <p class="wd-en">{{ current.en || '暂无英文释义' }}</p>
            </template>
          </div>
        </div>
        <div class="wd-foot">
          <button class="btn btn-ink" @click="advance">{{ isLast ? '完成本轮' : '下一题' }}</button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* ===== 选择题单词卡 ===== */
.choice-card{width:min(760px,100%);margin:0 auto;background:#fff;border:1px solid var(--line);border-radius:22px;padding:22px 26px 26px;box-shadow:0 18px 50px rgba(18,38,58,.06)}
.cc-head{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:var(--muted);letter-spacing:.06em}
.cc-word-box{text-align:center;padding:26px 0 30px}
.cc-word{font-family:Georgia,serif;font-size:46px;line-height:1.15;color:var(--ink);cursor:pointer;user-select:none;transition:color .15s}
.cc-word:hover{color:var(--coral)}
.cc-ipa{margin-top:6px;font-size:13px;color:var(--muted)}
.cc-audio{display:flex;justify-content:center;gap:8px;margin-top:12px}
.cc-audio-btn{border:1px solid var(--line);background:#fff;border-radius:999px;padding:5px 14px;font-size:11.5px;color:var(--ink);cursor:pointer}
.cc-audio-btn:hover{background:var(--paper-2)}
.cc-audio-btn.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.cc-mnemonic{margin:16px auto 0;max-width:560px;font-size:12.5px;line-height:1.9;color:var(--coral-dark);background:var(--coral-soft);border-radius:12px;padding:10px 14px;text-align:left}
.cc-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.cc-option{display:flex;align-items:center;gap:8px;text-align:left;border:1px solid var(--line);background:var(--paper-2);border-radius:14px;padding:14px 16px;font-size:13px;line-height:1.6;color:var(--ink);cursor:pointer;transition:border-color .15s,background .15s,transform .15s}
.cc-option:hover:not(:disabled){border-color:var(--ink);background:#fff;transform:translateY(-1px)}
.cc-option.is-correct{border-color:var(--teal);background:var(--teal-soft);color:var(--teal-dark)}
.cc-option.is-wrong{border-color:var(--coral);background:var(--coral-soft);color:var(--coral-dark)}
.cc-option.is-dim{opacity:.55}
.cc-pos{flex:none;font-size:11px;color:var(--muted);font-style:italic}
.cc-meaning{flex:1}
.cc-example{margin-top:16px;background:var(--paper-2);border:1px solid var(--line);border-radius:12px;padding:12px 15px}
.cc-example .en{font-size:12.5px;line-height:1.8;color:var(--ink);margin:0}
.cc-example .cn{font-size:12px;color:var(--muted);margin:4px 0 0}
.cc-actions{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:18px}
.cc-result{font-size:12px}
.cc-result.ok{color:var(--teal-dark)}
.cc-result.bad{color:var(--coral-dark)}
/* ===== 单词详情弹窗 ===== */
.wd-mask{position:fixed;inset:0;background:rgba(18,38,58,.42);display:flex;align-items:center;justify-content:center;padding:24px;z-index:90}
.wd-modal{width:min(560px,100%);max-height:88vh;overflow:auto;background:#fff;border-radius:22px;box-shadow:0 30px 80px rgba(18,38,58,.25);position:relative;display:flex;flex-direction:column}
.wd-close{position:absolute;right:14px;top:12px;border:0;background:rgba(255,255,255,.72);width:30px;height:30px;border-radius:50%;font-size:18px;line-height:1;cursor:pointer;color:var(--ink)}
.wd-top{padding:26px 26px 20px;background:var(--art-bg1,var(--teal-soft));display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.wd-word{flex:1 0 100%;font-family:Georgia,serif;font-size:32px;color:var(--art-ink,var(--teal-dark))}
.wd-sub{display:flex;gap:10px;font-size:12px;color:var(--art-ink,var(--teal-dark));opacity:.8;flex:1}
.wd-pos{font-style:italic}
.wd-audio{border:1px solid rgba(0,0,0,.12);background:rgba(255,255,255,.7);border-radius:999px;padding:4px 12px;font-size:11px;cursor:pointer;color:var(--art-ink,var(--teal-dark))}
.wd-body{padding:20px 26px 8px;display:flex;flex-direction:column;gap:12px}
.wd-def{font-size:15px;line-height:1.7;color:var(--ink)}
.wd-def span{display:block;font-size:12px;color:var(--muted);margin-top:2px}
.wd-example{background:var(--paper-2);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.wd-example .en{font-size:12.5px;line-height:1.8;color:var(--ink);margin:0}
.wd-example .cn{font-size:12px;color:var(--muted);margin:4px 0 0}
.wd-tabs{display:flex;flex-wrap:wrap;gap:8px;margin-top:4px}
.wd-tab{border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 14px;font-size:11.5px;color:var(--muted);cursor:pointer}
.wd-tab.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.wd-panel{padding:10px 0 4px;min-height:80px}
.wd-colloc{display:flex;flex-wrap:wrap;gap:8px}
.wd-colloc span{font-size:12px;padding:6px 11px;border-radius:999px;background:var(--paper-2);color:var(--ink)}
.wd-mnemonic{margin:0;font-size:13px;line-height:1.9;color:var(--coral-dark)}
.wd-en{margin:0;font-size:13px;line-height:1.9;color:var(--ink)}
.wd-muted{margin:0;font-size:12px;color:var(--muted)}
.wd-foot{padding:14px 26px 22px;margin-top:auto}
.wd-foot .btn{width:100%}
@media (max-width:720px){
  .cc-word{font-size:34px}
  .cc-options{grid-template-columns:1fr}
}
</style>
