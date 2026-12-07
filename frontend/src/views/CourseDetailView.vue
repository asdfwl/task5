<!--
  文件：CourseDetailView.vue
  职责：课程详情页，展示课程信息、目录与进度，支持关注课程、标记课时完成、讨论区发言
  路由：/app/course/:slug
  关键区块：面包屑、课程头部（信息+封面）、Tab 切换、课程概览、课程目录、讨论区
-->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { get, post } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const route = useRoute()
const auth = useAuthStore()
const slug = route.params.slug

const course = ref(null)
const loading = ref(true)
const error = ref('')
const tab = ref('overview')
const msg = ref('')
const msgSending = ref(false)
const pageError = ref('')

// ---- Tab 配置 ----
const tabs = [
  { key: 'overview', label: '课程概览' },
  { key: 'catalog', label: '课程目录' },
  { key: 'discussion', label: '讨论区' }
]

// ---- 进度统计计算 ----
const completedCount = computed(() => {
  if (!course.value) return 0
  return course.value.units.reduce((n, u) => n + u.lessons.filter((l) => l.completed).length, 0)
})

const totalLessons = computed(() => {
  if (!course.value) return 0
  return course.value.units.reduce((n, u) => n + u.lessons.length, 0)
})

function unitDone(unit) {
  return unit.lessons.length > 0 && unit.lessons.every((l) => l.completed)
}

// ---- 数据获取：课程详情 ----
onMounted(async () => {
  try {
    course.value = await get(`/courses/${slug}`)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

// ---- 交互：关注课程 ----
async function toggleFollow() {
  if (!course.value) return
  try {
    const r = await post(`/courses/${slug}/follow`)
    course.value.followed = r.followed
  } catch (e) {
    pageError.value = e.message
  }
}

// ---- 交互：标记课时完成 ----
async function completeLesson(lesson) {
  if (lesson.completed || lesson._busy) return
  lesson.completed = false // 乐观等待
  lesson._busy = true
  try {
    const r = await post(`/courses/${slug}/lessons/${lesson.id}/complete`)
    lesson.completed = true
    course.value.progress = r.progress
  } catch (e) {
    pageError.value = e.message
  } finally {
    lesson._busy = false
  }
}

// ---- 交互：发布讨论 ----
async function sendMessage() {
  const text = msg.value.trim()
  if (!text || msgSending.value) return
  msgSending.value = true
  try {
    const item = await post(`/courses/${slug}/discussion`, { text })
    course.value.discussion.unshift(item)
    msg.value = ''
  } catch (e) {
    pageError.value = e.message
  } finally {
    msgSending.value = false
  }
}
</script>

<template>
  <section class="view">
    <div v-if="loading" class="state-block loading">加载中…</div>
    <div v-else-if="error" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b><p>{{ error }}</p>
      <router-link class="btn btn-ink" to="/app/courses">返回课程中心</router-link>
    </div>

    <template v-else-if="course">
      <div class="crumb"><router-link to="/app/courses">课程中心</router-link> <Icon name="chevron" size="sm" /> <b>{{ course.title }}</b></div>
      <div v-if="pageError" class="form-alert">{{ pageError }}</div>

      <!-- ===== 课程头部：信息与封面 ===== -->
      <div class="course-hero">
        <div class="course-hero-info">
          <div class="badge-row">
            <span v-for="t in course.tags" :key="t" class="tag">{{ t }}</span>
            <span class="tag coral">{{ course.badge }}</span>
            <span v-if="course.rating" class="tag gold"><Icon name="star" size="sm" style="display:inline;vertical-align:-2px" /> {{ course.rating }}</span>
          </div>
          <h1>{{ course.title }}</h1>
          <p class="desc">{{ course.desc }}</p>
          <div class="course-facts">
            <div class="fact"><div class="v">{{ course.facts.lessons }}</div><div class="k">节课</div></div>
            <div class="fact"><div class="v">{{ course.facts.units }}</div><div class="k">个单元</div></div>
            <div class="fact"><div class="v">{{ course.facts.hours }}h</div><div class="k">总时长</div></div>
            <div class="fact"><div class="v">{{ course.facts.learners }}</div><div class="k">人在学</div></div>
          </div>
          <div class="teacher-line">
            <span class="avatar">{{ (course.teacher.name || '师').charAt(0) }}</span>
            <div><div class="n">{{ course.teacher.name }} · 主讲</div><div class="r">{{ course.teacher.title }}</div></div>
            <button class="btn" :class="{ followed: course.followed }" @click="toggleFollow">
              {{ course.followed ? '已关注' : '关注' }}
            </button>
          </div>
        </div>
        <div class="course-cover-lg" :class="course.cover !== 'c1' ? course.cover : ''">
          <div class="cover-kicker">UNIT 06 · ACADEMIC LECTURE</div>
          <div class="cover-big">Listening<br>in context.</div>
          <div class="cover-bottom">
            <button class="play-btn" aria-label="试听"><Icon name="play" size="lg" /></button>
            <div class="cover-note">字幕可切换 · 0.75–1.5x</div>
          </div>
        </div>
      </div>

      <!-- ===== Tab 切换栏 ===== -->
      <div class="tabs">
        <button
          v-for="t in tabs" :key="t.key" class="tab" :class="{ active: tab === t.key }"
          type="button" @click="tab = t.key"
        >
          {{ t.label }}
          <span v-if="t.key === 'discussion'" style="font-size:9px;background:var(--paper-2);color:var(--muted);padding:1px 6px;border-radius:9px">{{ course.discussion.length }}</span>
        </button>
      </div>

      <!-- 课程概览 -->
      <div v-if="tab === 'overview'" class="course-layout">
        <div class="panel">
          <div class="panel-head"><h3>课程亮点</h3></div>
          <div class="goal"><Icon name="check" size="sm" /> 不刷题海，把每一段材料真正听懂、真正开口</div>
          <div class="goal"><Icon name="check" size="sm" /> 「盲听—精听—跟读—复述」四步法闭环训练</div>
          <div class="goal"><Icon name="check" size="sm" /> AI 即时评分与逐音纠错，练完立刻知道差距</div>
          <div class="goal"><Icon name="check" size="sm" /> 高频场景全覆盖，学完就能用进真实生活</div>
          <div class="goal"><Icon name="check" size="sm" /> 遗忘曲线安排复习，学过的内容留得住</div>
        </div>
        <div>
          <div class="panel side-panel">
            <div class="progress-block">
              <div class="top"><span>我的学习进度</span><b>{{ course.progress }}%</b></div>
              <div class="bar"><span :style="{ width: course.progress + '%' }"></span></div>
              <div class="hint">已完成 {{ completedCount }} / {{ totalLessons }} 节</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 课程目录 -->
      <div v-if="tab === 'catalog'" class="course-layout">
        <div class="panel">
          <div class="panel-head"><h3>课程目录</h3><span class="meta">已完成 {{ completedCount }} / {{ totalLessons }} 节</span></div>
          <div v-for="(unit, ui) in course.units" :key="ui" class="chapter">
            <div class="chapter-head">
              <span class="ch-no" :style="unitDone(unit) ? 'background:var(--teal-soft);color:var(--teal-dark)' : ''">{{ String(ui + 1).padStart(2, '0') }}</span>
              <div class="ch-copy"><div class="t">{{ unit.title }}</div><div class="l">{{ unit.lessons.length }} 节课</div></div>
              <span class="ch-state" :class="unitDone(unit) ? 'state-done' : 'state-now'">{{ unitDone(unit) ? '已完成' : '进行中' }}</span>
            </div>
            <div>
              <div v-for="lesson in unit.lessons" :key="lesson.id" class="lesson">
                <span v-if="lesson.completed" class="lesson-done"><Icon name="check" size="sm" style="width:11px;height:11px" /></span>
                <Icon v-else name="play" size="sm" />
                <div class="lesson-copy">
                  <div class="lt">{{ lesson.title }}</div>
                  <div class="ls">{{ lesson.summary }}</div>
                </div>
                <span class="len">{{ lesson.len }}</span>
                <button v-if="!lesson.completed" class="btn btn-soft" :disabled="lesson._busy" @click="completeLesson(lesson)">
                  {{ lesson._busy ? '提交中…' : '标记完成' }}
                </button>
              </div>
            </div>
          </div>
        </div>
        <div>
          <div class="panel side-panel">
            <div class="progress-block">
              <div class="top"><span>我的学习进度</span><b>{{ course.progress }}%</b></div>
              <div class="bar"><span :style="{ width: course.progress + '%' }"></span></div>
              <div class="hint">已完成 {{ completedCount }} / {{ totalLessons }} 节</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 讨论区 -->
      <div v-if="tab === 'discussion'" class="panel">
        <div class="panel-head" style="margin-bottom:2px"><h3>讨论区</h3><span class="meta">{{ course.discussion.length }} 条讨论</span></div>
        <div class="discussion-form">
          <textarea v-model="msg" maxlength="500" placeholder="分享你的笔记、疑问或学习心得…" aria-label="发布讨论"></textarea>
          <span style="font-size:9.5px;color:var(--muted);flex:0 0 auto;padding-bottom:8px">{{ msg.length }} / 500</span>
          <button class="btn btn-ink" type="button" :disabled="msgSending || !msg.trim()" @click="sendMessage">{{ msgSending ? '发布中…' : '发布' }}</button>
        </div>
        <div v-if="!course.discussion.length" class="muted" style="font-size:11.5px;padding:18px 0 4px">还没有讨论，来发第一条吧。</div>
        <div v-for="(d, i) in course.discussion" :key="i" class="discussion-item">
          <div class="di-head">
            <span class="di-avatar">{{ (d.name || '学').charAt(0) }}</span>
            <b>{{ d.name }}</b>
            <span class="di-time">{{ d.time }}</span>
          </div>
          <p>{{ d.text }}</p>
        </div>
      </div>
    </template>
  </section>
</template>
