<!--
  文件：DashboardView.vue
  职责：学习首页（仪表盘），展示问候语、今日学习数据、学习计划、统计卡片和本周学习节奏柱状图
  路由：/app/dashboard
  关键区块：页面头部问候、今日学习主卡、今日学习计划、统计卡片行、本周学习节奏图
-->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { get } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'
import StatCard from '../components/StatCard.vue'
import PlanList from '../components/PlanList.vue'

const auth = useAuthStore()
const loading = ref(true)
const error = ref('')
const data = ref(null)

// ---- 问候语与日期 ----
const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return 'Good morning'
  if (h < 18) return 'Good afternoon'
  return 'Good evening'
})

const dateText = computed(() => {
  const d = new Date()
  const days = ['日', '一', '二', '三', '四', '五', '六']
  return `${d.getMonth() + 1} 月 ${d.getDate()} 日 星期${days[d.getDay()]} · 今天也留 20 分钟给英语吧。`
})

// ---- 统计计算（正确率 / 本周峰值） ----
const accuracy = computed(() => {
  const t = data.value?.today
  if (!t || !t.answered) return 0
  return Math.round((t.correct / t.answered) * 100)
})

const weekMax = computed(() => {
  const w = data.value?.week || []
  return Math.max(1, ...w.map((d) => d.minutes))
})

// ---- 数据获取 ----
onMounted(async () => {
  try {
    data.value = await get('/dashboard/')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section class="view">
    <!-- ===== 页面头部：问候语与连续学习天数 ===== -->
    <div class="page-head">
      <div>
        <h1>{{ greeting }}, <b>{{ auth.user?.name || '同学' }}</b></h1>
        <div class="sub">{{ dateText }}</div>
      </div>
      <div class="head-actions">
        <span v-if="data" class="pill streak-pill" style="border:0"><Icon name="flame" size="sm" /> 连续学习 {{ data.streak }} 天</span>
      </div>
    </div>

    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b>
      <p>{{ error }}</p>
    </div>

    <div v-else-if="data" class="dash-grid">
      <!-- ===== 今日学习主卡 ===== -->
      <div class="hero-learn">
        <div>
          <div class="eyebrow">TODAY'S PRACTICE</div>
          <h2>今天的英语时间</h2>
          <div class="course-line"><Icon name="clock" size="sm" /> 坚持每日练习，连续 {{ data.streak }} 天</div>
        </div>
        <div class="today-mini">
          <div class="tm"><b>{{ data.today.minutes }}</b><span>学习分钟</span></div>
          <div class="tm"><b>{{ data.today.words }}</b><span>背单词</span></div>
          <div class="tm"><b>{{ accuracy }}%</b><span>答题正确率</span></div>
        </div>
        <div class="hero-cta-row">
          <router-link class="btn" to="/app/vocab">继续学习 <Icon name="arrow" size="sm" /></router-link>
        </div>
      </div>

      <!-- ===== 今日学习计划 ===== -->
      <div class="plan-card">
        <div class="card-head"><h3>今日学习计划</h3></div>
        <PlanList :items="data.plan" />
      </div>

      <!-- ===== 统计卡片行 ===== -->
      <div class="stat-row">
        <StatCard icon="book" tone="gold" :value="data.stats.wordsLearned" unit="词" label="已学词数" />
        <StatCard icon="layers" tone="teal" :value="data.stats.coursesActive" unit="门" label="在学课程" />
        <StatCard icon="spark" tone="coral" :value="data.stats.xp" unit="XP" label="累计经验值" />
      </div>

      <!-- ===== 本周学习节奏柱状图 ===== -->
      <div class="activity-card">
        <div class="card-head" style="margin-bottom:0">
          <div><h3>本周学习节奏</h3><div style="font-size:10.5px;color:var(--muted);margin-top:2px">每天 20 分钟，把英语变成日常</div></div>
          <div class="legend"><span><i class="l1"></i>最高</span><span><i class="l2"></i>学习时长</span></div>
        </div>
        <div class="bars">
          <div v-for="(d, i) in data.week" :key="i" class="bar-col" :class="{ today: d.minutes === weekMax && d.minutes > 0 }">
            <span class="bar-val">{{ d.minutes }}'</span>
            <div class="bar-stack"><div class="bar-fill" :style="{ height: Math.max(3, Math.round(d.minutes / weekMax * 100)) + '%' }"></div></div>
            <span class="bar-label">周{{ d.label }}</span>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
