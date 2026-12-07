<!--
  文件：ReportView.vue
  职责：学习报告页，按周/月展示学习指标、时长趋势、28 天热力图、六维能力、课程进度、词汇量与薄弱项突破计划
  路由：/app/report
  关键区块：周期切换（本周/本月）、个人信息条、指标卡行、时长趋势与热力图、六维能力/课程进度/词汇量、薄弱项与计划生成
-->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { get, post } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const auth = useAuthStore()
const period = ref('week')
const data = ref(null)
const loading = ref(true)
const error = ref('')

const userRole = computed(() => ({ admin: '管理员', teacher: '教师', student: '学习者' }[auth.user?.role] || '学习者'))

const planSending = ref(false)
const planMsg = ref('')
const planError = ref('')

// ---- 统计计算（趋势峰值 / 周期文本 / 词汇目标进度） ----
const weekMax = computed(() => {
  const days = data.value?.week || []
  return Math.max(1, ...days.map((d) => d.minutes))
})

const rangeText = computed(() => {
  if (!data.value) return ''
  return `${data.value.startDate} → ${data.value.endDate}`
})

const speakingAvg = computed(() => Math.round(data.value?.summary?.speakingAvg ?? 0))

const vocabGoalPct = computed(() => {
  const v = data.value?.vocab
  if (!v || !v.goal) return 0
  return Math.min(100, Math.round((v.learned / v.goal) * 100))
})

// ---- 展示辅助：分数档位 / 柱状高度 ----
function scoreTone(score) {
  const n = Number(score) || 0
  if (n >= 80) return 'teal'
  if (n >= 60) return 'gold'
  return 'coral'
}

function barHeight(minutes) {
  return `${Math.max(3, Math.round((minutes / weekMax.value) * 100))}%`
}

// ---- 数据获取与周期切换 ----
async function load() {
  loading.value = true
  error.value = ''
  planMsg.value = ''
  planError.value = ''
  try {
    data.value = await get(`/report/?period=${period.value}`)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)

function switchPeriod(p) {
  if (period.value === p) return
  period.value = p
  load()
}

// ---- 生成学习计划（基于薄弱项） ----
async function generatePlan() {
  if (planSending.value) return
  planSending.value = true
  planMsg.value = ''
  planError.value = ''
  try {
    const r = await post('/report/next-plan')
    const count = r.created?.length ?? 0
    planMsg.value = count
      ? `已生成 ${count} 条今日计划，可去学习首页查看`
      : '这些计划已经在你的今日任务里了，无需重复生成'
    if (data.value && r.weakPoints) data.value.weakPoints = r.weakPoints
  } catch (e) {
    planError.value = e.message
  } finally {
    planSending.value = false
  }
}
</script>

<template>
  <section class="view report-view">
    <div class="page-head report-page-head">
      <div>
        <div class="eyebrow">LEARNING REPORT</div>
        <h1>学习报告</h1>
        <div class="sub">把每一次练习沉淀成看得见的进步，找到真正值得投入的方向。</div>
      </div>
      <div class="head-actions">
        <div class="report-head-tabs">
          <button class="report-tab" :class="{ active: period === 'week' }" type="button" @click="switchPeriod('week')">本周</button>
          <button class="report-tab" :class="{ active: period === 'month' }" type="button" @click="switchPeriod('month')">本月</button>
        </div>
      </div>
    </div>

    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b>
      <p>{{ error }}</p>
      <button class="btn btn-ink" type="button" @click="load">重新加载</button>
    </div>
    <div v-else-if="!data" class="state-block">
      <div class="state-ic"><Icon name="chart" /></div>
      <b>暂无报告数据</b>
      <p>先去完成一次学习，再回来看看你的进步。</p>
    </div>

    <template v-else>
      <!-- ===== 个人信息条 ===== -->
      <div class="profile-strip">
        <span class="profile-avatar">{{ (auth.user?.name || '学').charAt(0) }}</span>
        <div class="profile-info">
          <b>{{ auth.user?.name || '学习者' }}</b>
          <span>{{ auth.user?.account }}</span>
        </div>
        <div class="profile-tags">
          <span class="tag">{{ userRole }}</span>
          <span v-if="auth.user?.level" class="tag coral">CEFR {{ auth.user.level }}</span>
          <span v-if="auth.user?.target" class="tag gold">目标 {{ auth.user.target }}</span>
        </div>
      </div>

      <!-- ===== 核心指标卡行 ===== -->
      <div class="rp-metrics">
        <div class="rp-metric">
          <div class="k">学习分钟</div>
          <div class="v">{{ data.summary.minutes }}<small>分钟</small></div>
          <div class="s">{{ period === 'week' ? '本周累计' : '本月累计' }}</div>
        </div>
        <div class="rp-metric">
          <div class="k">新学词</div>
          <div class="v">{{ data.summary.wordsLearned }}<small>词</small></div>
          <div class="s">首次掌握</div>
        </div>
        <div class="rp-metric">
          <div class="k">复习词</div>
          <div class="v">{{ data.summary.wordsReviewed }}<small>词</small></div>
          <div class="s">到期巩固</div>
        </div>
        <div class="rp-metric">
          <div class="k">正确率</div>
          <div class="v">{{ Math.round(data.summary.accuracy) }}<small>%</small></div>
          <div class="s">答题表现</div>
        </div>
        <div class="rp-metric">
          <div class="k">完成课时</div>
          <div class="v">{{ data.summary.lessonsCompleted }}<small>节</small></div>
          <div class="s">课程推进</div>
        </div>
        <div class="rp-metric">
          <div class="k">口语练习</div>
          <div class="v">{{ data.summary.speakingAttempts }}<small>次</small></div>
          <div class="s">平均分 {{ speakingAvg }}</div>
        </div>
      </div>

      <!-- ===== 学习时长趋势 + 28 天热力图 ===== -->
      <div class="rp-grid">
        <div class="panel">
          <div class="panel-head">
            <div>
              <h3>学习时长趋势</h3>
              <div class="rp-note">{{ period === 'week' ? '本周每日学习分钟' : '本月每周学习分钟' }}</div>
            </div>
            <span class="meta">{{ rangeText }}</span>
          </div>
          <div v-if="data.week.length" class="bars">
            <div v-for="(d, i) in data.week" :key="i" class="bar-col" :title="`${d.label} · ${d.minutes} 分钟`">
              <span class="bar-val">{{ d.minutes }}'</span>
              <div class="bar-stack"><div class="bar-fill" :style="{ height: barHeight(d.minutes) }"></div></div>
              <span class="bar-label">{{ d.label }}</span>
            </div>
          </div>
          <div v-else class="rp-empty">本周期还没有学习时长记录。</div>
        </div>

        <div class="panel">
          <div class="panel-head">
            <div>
              <h3>28 天热力图</h3>
              <div class="rp-note">颜色越深，学习越久</div>
            </div>
          </div>
          <div class="rp-heat">
            <div
              v-for="d in data.heatmap" :key="d.date" class="rp-cell" :class="`l${d.level}`"
              :title="`${d.date} · ${d.minutes} 分钟`"
            ></div>
          </div>
          <div class="rp-heat-legend">
            <span>少</span><i class="l0"></i><i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i><span>多</span>
          </div>
        </div>
      </div>

      <!-- ===== 六维能力 / 课程进度 / 词汇量 / 薄弱项突破 ===== -->
      <div class="rp-grid2">
        <div class="rp-col">
          <div class="panel">
            <div class="panel-head"><h3>六维能力</h3><span class="meta">满分 100</span></div>
            <div class="rp-dim">
              <div v-for="d in data.dimensions" :key="d.key" class="rp-dim-row">
                <span class="lb">{{ d.label }}</span>
                <div class="rp-dim-track"><span :class="scoreTone(d.score)" :style="{ width: Math.max(2, Math.min(100, d.score)) + '%' }"></span></div>
                <span class="sc" :class="scoreTone(d.score)">{{ Math.round(d.score) }}</span>
              </div>
            </div>
          </div>

          <div class="panel">
            <div class="panel-head"><h3>课程进度</h3><span class="meta">{{ data.courses.length }} 门</span></div>
            <div v-if="data.courses.length">
              <div v-for="c in data.courses" :key="c.slug" class="rp-course">
                <div class="rp-course-head"><b>{{ c.title }}</b><span>{{ c.progress }}%</span></div>
                <div class="rp-course-track"><span :style="{ width: Math.max(0, Math.min(100, c.progress)) + '%' }"></span></div>
              </div>
            </div>
            <div v-else class="rp-empty">还没有在学课程，去课程中心挑一门吧。</div>
          </div>

          <div class="panel">
            <div class="panel-head"><h3>词汇量</h3><span class="meta">当前 / 目标</span></div>
            <div class="rp-vg">
              <div class="rp-vg-nums">
                <div class="rp-vg-item">
                  <span class="k">当前词汇量</span>
                  <div class="n"><b>{{ data.vocab.learned.toLocaleString() }}</b><span>词</span></div>
                </div>
                <div class="rp-vg-item">
                  <span class="k">目标词汇量</span>
                  <div class="n"><b>{{ data.vocab.goal.toLocaleString() }}</b><span>词</span></div>
                </div>
              </div>
              <div class="rp-course-track rp-vg-track">
                <span :style="{ width: vocabGoalPct + '%' }"></span>
              </div>
              <div class="rp-vg-note">
                {{ vocabGoalPct >= 100
                  ? '已达成目标词汇量，继续保持！'
                  : `距离目标还差 ${(data.vocab.goal - data.vocab.learned).toLocaleString()} 词` }}
              </div>
            </div>
          </div>
        </div>

        <div class="rp-col">
          <div class="panel rp-plan-panel">
            <div class="panel-head"><h3>薄弱项突破</h3><span class="meta">{{ data.weakPoints.length }} 项</span></div>
            <div v-if="data.weakPoints.length" class="rp-weak">
              <div v-for="w in data.weakPoints" :key="w.title" class="rp-weak-card">
                <span class="sc" :class="scoreTone(w.score)">{{ Math.round(w.score) }}</span>
                <div class="copy">
                  <div class="t">{{ w.title }}</div>
                  <div class="w">{{ w.why }}</div>
                  <div class="a"><Icon name="arrow" size="sm" /> {{ w.action }}</div>
                </div>
              </div>
            </div>
            <div v-else class="rp-empty">当前没有明显短板，保持节奏就好。</div>

            <div v-if="planMsg" class="form-alert ok">{{ planMsg }}</div>
            <div v-if="planError" class="form-alert">{{ planError }}</div>
            <button class="btn btn-ink rp-plan-btn" type="button" :disabled="planSending" @click="generatePlan">
              <Icon name="spark" size="sm" /> {{ planSending ? '生成中…' : '生成学习计划' }}
            </button>
          </div>

          <div class="panel">
            <div class="panel-head"><h3>词汇与口语</h3><span class="meta">累计</span></div>
            <div class="rp-mini">
              <div class="rp-mini-card">
                <div class="k">已学词</div>
                <div class="v">{{ data.vocab.learned }}<small> / {{ data.vocab.total }}</small></div>
                <div class="s">词汇库覆盖</div>
              </div>
              <div class="rp-mini-card">
                <div class="k">口语练习</div>
                <div class="v">{{ data.speaking.attempts }}<small>次</small></div>
                <div class="s">平均分 {{ Math.round(data.speaking.avgScore) }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </section>
</template>
