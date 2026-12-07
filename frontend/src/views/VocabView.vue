<!--
  文件：VocabView.vue
  职责：背单词首页（词汇工作室），展示词书列表、今日学习目标与进度、XP 统计，可设置每日目标、进入听写/新学/复习
  路由：/app/vocab
  关键区块：页面头部、词书切换网格、今日学习卡（环形进度）、指标网格、每日目标设置
-->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { get, put } from '../api/client'
import Icon from '../components/Icon.vue'
import RingProgress from '../components/RingProgress.vue'

const router = useRouter()

const books = ref([])
const state = ref(null)
const loading = ref(true)
const error = ref('')
const goalInput = ref(20)
const goalSaving = ref(false)
const pageError = ref('')

// ---- 统计计算（今日进度 / 正确率 / 计划） ----
const currentBook = computed(() => books.value.find((b) => b.id === state.value?.bookId) || books.value[0])

const todayPct = computed(() => {
  const s = state.value
  if (!s || !s.dailyGoal) return 0
  return Math.min(100, Math.round((s.today.learned / s.dailyGoal) * 100))
})

const accuracy = computed(() => {
  const t = state.value?.today
  if (!t || !t.answered) return 0
  return Math.round((t.correct / t.answered) * 100)
})

const planNew = computed(() => state.value?.plan?.newRemaining ?? 0)
const planReview = computed(() => state.value?.plan?.dueReview ?? 0)

const dateLine = computed(() => {
  const d = new Date()
  const days = ['SUNDAY', 'MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY']
  return { en: days[d.getDay()], cn: `${d.getMonth() + 1} 月 ${d.getDate()} 日` }
})

// ---- 数据获取：词书列表 + 学习状态 ----
async function load() {
  loading.value = true
  error.value = ''
  try {
    const [b, s] = await Promise.all([get('/vocab/books'), get('/vocab/state')])
    books.value = b
    state.value = s
    goalInput.value = s.dailyGoal
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)

// ---- 交互：保存每日目标 ----
async function saveGoal() {
  const v = Number(goalInput.value)
  if (!Number.isInteger(v) || v < 1 || v > 200) {
    pageError.value = '每日目标需为 1–200 之间的整数'
    return
  }
  goalSaving.value = true
  pageError.value = ''
  try {
    state.value = await put('/vocab/state', { dailyGoal: v })
    goalInput.value = state.value.dailyGoal
  } catch (e) {
    pageError.value = e.message
  } finally {
    goalSaving.value = false
  }
}

// ---- 交互：跳转词书 / 听写练习 ----
function toneClass(tone) {
  return `tone-${tone || 'teal'}`
}

function openBook(book) {
  router.push({ name: 'vocab-book', params: { bookId: book.id } })
}

function openDictation() {
  if (!currentBook.value) return
  router.push({ name: 'vocab-book', params: { bookId: currentBook.value.id }, query: { dictate: '1' } })
}
</script>

<template>
  <section class="view vocab-view">
    <div class="page-head vocab-page-head">
      <div>
        <div class="eyebrow">VOCABULARY STUDIO</div>
        <h1>背单词，<b>像看画一样。</b></h1>
        <div class="sub">图像联想、主动回忆、间隔复习，把"见过"变成"记得"。</div>
      </div>
      <div class="head-actions">
        <span class="pill"><Icon name="flame" size="sm" /> XP <b style="font-family:Georgia,serif">{{ state?.xp ?? 0 }}</b></span>
      </div>
    </div>

    <div v-if="pageError" class="form-alert">{{ pageError }}</div>
    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b><p>{{ error }}</p>
    </div>

    <template v-else-if="state">
      <!-- ===== 词书切换网格 ===== -->
      <div class="books-head">
        <div><h2>选择你的词书</h2><p>点击词书查看全部单词，点任意单词即可学习；进入闪卡学习时会自动设为当前词书。</p></div>
        <button class="books-dictate" type="button" @click="openDictation">听写练习</button>
      </div>
      <div class="book-grid" style="margin-bottom:22px">
        <div
          v-for="b in books" :key="b.id" class="book-card" :class="{ active: b.id === state.bookId }"
          @click="openBook(b)"
        >
          <div class="book-cover" :class="toneClass(b.tone)">
            <div class="bc-en">{{ b.en }}</div>
            <div class="bc-name">{{ b.name }}</div>
            <span class="bc-tag">{{ b.tag }}</span>
            <div class="bc-num">{{ b.total }}<small>WORDS</small></div>
          </div>
          <div class="book-body">
            <div class="bm">{{ b.tag }}</div>
            <h3>{{ b.name }}</h3>
            <p>{{ b.desc }}</p>
            <div class="book-progress">
              <div class="bp-meta"><span>学习进度</span><span>{{ b.learned }} / {{ b.total }}</span></div>
              <div class="bp-track"><span :style="{ width: (b.total ? Math.round(b.learned / b.total * 100) : 0) + '%' }"></span></div>
            </div>
            <button class="book-action" type="button">{{ b.id === state.bookId ? '当前词书 · 查看词表' : '查看词表' }}</button>
          </div>
        </div>
      </div>

      <!-- ===== 今日学习卡（环形进度 + 计划 + 目标设置） ===== -->
      <div class="vocab-dash">
        <div class="daily-card">
          <div class="daily-top">
            <div>
              <div class="eyebrow">TODAY'S GOAL</div>
              <h2>今日 · {{ currentBook?.name || '词书' }}</h2>
              <p>完成每日目标即可保持连胜。新学与复习都会计入今日进度。</p>
            </div>
            <div class="daily-date">{{ dateLine.en }}<b>{{ dateLine.cn }}</b></div>
          </div>
          <div class="daily-core">
            <div class="daily-ring"><RingProgress :percent="todayPct" :size="108" :stroke="7" dark :text="todayPct + '%'" sub="今日目标" /></div>
            <div class="daily-counts">
              <div class="daily-count"><b>{{ state.today.learned }} / {{ state.dailyGoal }}</b><span>新学进度</span></div>
              <div class="daily-count"><b>{{ state.today.answered }}</b><span>今日答题</span></div>
              <div class="daily-count"><b>{{ accuracy }}%</b><span>正确率</span></div>
            </div>
          </div>
          <div class="daily-plan">
            <div class="plan-head">
              <span>TODAY'S PLAN · 今日计划</span>
              <em>目标 {{ state.dailyGoal }} 词</em>
            </div>
            <div class="plan-grid">
              <div class="plan-item">
                <b>{{ planNew }}</b>
                <span>需新学 · 词</span>
              </div>
              <div class="plan-item">
                <b>{{ planReview }}</b>
                <span>需复习 · 词</span>
              </div>
            </div>
          </div>

          <div class="daily-actions">
            <router-link class="btn btn-coral" :to="{ path: '/app/vocab/session', query: { mode: 'learn' } }">
              开始新学 · {{ Math.max(0, (currentBook?.total ?? 0) - (currentBook?.learned ?? 0)) }} 词待学
            </router-link>
            <router-link class="btn btn-ghost" :to="{ path: '/app/vocab/session', query: { mode: 'review' } }">复习到期词</router-link>
            <div class="goal-control">
              每日目标
              <input v-model="goalInput" class="goal-input" type="number" min="1" max="200" aria-label="每日目标词数">
              <button class="goal-save" type="button" :disabled="goalSaving" @click="saveGoal">{{ goalSaving ? '保存中' : '保存' }}</button>
            </div>
          </div>
        </div>

        <!-- ===== 指标网格与记忆小贴士 ===== -->
        <div class="metric-grid">
          <div class="vmetric"><div class="k">今日已学</div><div class="v">{{ state.today.learned }} <small>词</small></div><div class="s">目标 {{ state.dailyGoal }} 词</div></div>
          <div class="vmetric"><div class="k">今日复习</div><div class="v">{{ state.today.reviewed }} <small>词</small></div><div class="s">到期词优先</div></div>
          <div class="vmetric"><div class="k">累计 XP</div><div class="v">{{ state.xp }}</div><div class="s">答对 +10 XP</div></div>
          <div class="vmetric"><div class="k">生词本</div><div class="v">{{ state.notebook?.length ?? 0 }} <small>词</small></div><div class="s">自动收录错词</div></div>
          <div class="tip-card" style="grid-column:span 2">
            <h3>记忆小贴士</h3>
            <p>不追求一次背熟，而是在快忘记的时候再见一面。今天的到期复习词，就是系统为你算好的"最佳重逢时间"。</p>
          </div>
        </div>
      </div>
    </template>
  </section>
</template>

<style scoped>
/* ===== 听写按钮 ===== */
.books-dictate{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:9px 18px;font-size:12.5px;cursor:pointer;white-space:nowrap;transition:background .15s,color .15s}
.books-dictate:hover{background:var(--ink);color:#fff;border-color:var(--ink)}
/* ===== 今日计划面板 ===== */
.daily-plan{position:relative;z-index:2;background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.09);border-radius:16px;padding:12px 16px 14px;margin-bottom:14px;display:flex;flex-direction:column;gap:9px}
.plan-head{display:flex;justify-content:space-between;align-items:baseline;font-size:10.5px;letter-spacing:.1em;color:var(--muted-2)}
.plan-head em{font-style:normal;letter-spacing:0;color:var(--muted-2)}
.plan-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.plan-item{display:flex;align-items:baseline;gap:7px}
.plan-item b{font-family:Georgia,serif;font-size:30px;font-weight:400;line-height:1;color:#fff}
.plan-item span{font-size:10.5px;color:var(--muted-2);white-space:nowrap}
</style>
