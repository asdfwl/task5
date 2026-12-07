<!--
  文件：CoursesView.vue
  职责：课程中心列表页，展示全部课程卡片（封面、进度、元信息），点击进入课程详情
  路由：/app/courses
  关键区块：页面头部、加载/异常/空状态、课程卡片网格
-->
<script setup>
import { onMounted, ref } from 'vue'
import { get } from '../api/client'
import Icon from '../components/Icon.vue'

const courses = ref([])
const loading = ref(true)
const error = ref('')

// ---- 数据获取：课程列表 ----
onMounted(async () => {
  try {
    courses.value = await get('/courses/')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section class="view">
    <div class="page-head">
      <div><h1>课程中心</h1><div class="sub">按目标与水平，找到下一门最合适的课。</div></div>
      <div class="head-actions"><span class="pill"><Icon name="target" size="sm" /> 全部 {{ courses.length }} 门课程</span></div>
    </div>

    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b><p>{{ error }}</p>
    </div>
    <div v-else-if="!courses.length" class="state-block">
      <div class="state-ic"><Icon name="book" /></div>
      <b>暂时没有课程</b><p>课程正在筹备中，请稍后再来看看。</p>
    </div>

    <!-- ===== 课程卡片网格 ===== -->
    <div v-else class="course-grid" style="margin-bottom:22px">
      <div
        v-for="c in courses" :key="c.slug" class="course-card"
        @click="$router.push(`/app/course/${c.slug}`)"
      >
        <div class="course-cover" :class="c.cover">
          <span class="course-badge">{{ c.badge }}</span>
          <div class="cover-title">{{ c.title.split('·')[0] }}<br>{{ c.title.split('·')[1] || '' }}</div>
        </div>
        <div class="course-body">
          <div class="course-meta">
            <span class="course-level-tag">{{ c.level }}</span>
            <span>{{ c.lessons }} 节课</span><span>·</span><span>{{ c.weeks }} 周</span><span>·</span><span>{{ c.hours }} 小时</span>
          </div>
          <h3>{{ c.title }}</h3>
          <p class="desc">{{ c.desc }}</p>
          <div class="course-prog"><span :style="{ width: c.progress + '%' }"></span></div>
          <div class="course-foot"><span>进度 {{ c.progress }}%</span><span style="font-weight:700;color:var(--ink)">{{ c.status === 'learning' ? '继续学习 →' : '开始学习 →' }}</span></div>
        </div>
      </div>
    </div>
  </section>
</template>
