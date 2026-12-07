<!--
  文件：TeacherView.vue
  职责：教师工作台，展示教学概览指标、我的课程、最近讨论，以及单课程学员名单与讨论区回复
  路由：/app/teacher（需教师/管理员角色）
  关键区块：概览指标卡、我的课程列表、最近讨论、学员名单表格、课程讨论区与回复框
-->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { get, post } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const auth = useAuthStore()
const loading = ref(true)
const error = ref('')
const notice = ref('')

const overview = ref(null)
const selected = ref(null)
const detail = ref(null)
const detailLoading = ref(false)

const msg = ref('')
const sending = ref(false)

const summary = computed(() => overview.value?.summary || {
  courses: 0, students: 0, avgProgress: 0, lessonsCompleted: 0, newMessages: 0
})

// ---- 数据获取：教学概览 + 默认打开第一门课 ----
onMounted(async () => {
  try {
    overview.value = await get('/teacher/overview')
    const first = overview.value.courses?.[0]
    if (first) await openCourse(first.slug)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

// ---- 切换课程：加载学员名单与讨论 ----
async function openCourse(slug) {
  if (selected.value === slug) return
  selected.value = slug
  detail.value = null
  detailLoading.value = true
  error.value = ''
  try {
    detail.value = await get(`/teacher/courses/${slug}`)
  } catch (e) {
    error.value = e.message
  } finally {
    detailLoading.value = false
  }
}

// ---- 教师回复讨论 ----
async function sendReply() {
  const text = msg.value.trim()
  if (!text || sending.value) return
  sending.value = true
  error.value = ''
  try {
    const item = await post(`/teacher/courses/${selected.value}/messages`, { text })
    detail.value.messages.push(item)
    msg.value = ''
    notice.value = '回复已发布'
    if (overview.value) {
      overview.value.recentMessages.unshift({
        course: selected.value,
        courseTitle: detail.value.course.title,
        name: item.name,
        text: item.text,
        time: item.time
      })
      overview.value.recentMessages = overview.value.recentMessages.slice(0, 6)
    }
  } catch (e) {
    error.value = e.message
  } finally {
    sending.value = false
  }
}

function jumpToCourse(slug) {
  openCourse(slug)
  document.getElementById('teacher-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>

<template>
  <section class="view teacher-view">
    <div class="page-head">
      <div>
        <div class="eyebrow">TEACHER STUDIO</div>
        <h1>教学工作台，<b>盯住每一份进步。</b></h1>
        <p class="sub">我的课程、学员名单与学习进度、课程讨论区，一眼掌握。</p>
      </div>
      <span class="pill tch-pill"><Icon name="users" size="sm" /> 教师权限</span>
    </div>

    <div v-if="error" class="form-alert" role="alert">{{ error }}</div>
    <div v-if="notice" class="form-alert ok" role="status">{{ notice }}</div>

    <div v-if="loading" class="state-block loading">正在加载教学数据…</div>

    <template v-else-if="overview">
      <!-- ===== 概览指标卡 ===== -->
      <div class="tch-grid">
        <article class="panel tch-card">
          <div class="tch-card-top"><span>我的课程</span><Icon name="book" size="sm" /></div>
          <div class="tch-num">{{ summary.courses }}</div>
          <div class="tch-meta">在授课程数量</div>
        </article>
        <article class="panel tch-card">
          <div class="tch-card-top"><span>在学学员</span><Icon name="users" size="sm" /></div>
          <div class="tch-num">{{ summary.students }}</div>
          <div class="tch-meta">已报名全部课程的去重学员</div>
        </article>
        <article class="panel tch-card">
          <div class="tch-card-top"><span>平均进度</span><Icon name="chart" size="sm" /></div>
          <div class="tch-num">{{ summary.avgProgress }}%</div>
          <div class="tch-meta">已完成 {{ summary.lessonsCompleted }} 节课</div>
        </article>
        <article class="panel tch-card">
          <div class="tch-card-top"><span>近 7 天讨论</span><Icon name="spark" size="sm" /></div>
          <div class="tch-num">{{ summary.newMessages }}</div>
          <div class="tch-meta">学员在课程讨论区的新留言</div>
        </article>
      </div>

      <div v-if="!overview.courses.length" class="state-block">
        <div class="state-ic"><Icon name="book" /></div>
        <b>暂时还没有归属的课程</b>
        <p>请联系管理员在「后台管理 · 课程管理」中把你设为授课教师。</p>
      </div>

      <template v-else>
        <!-- ===== 我的课程 + 最近讨论（双栏） ===== -->
        <div class="tch-cols">
          <div class="panel">
            <div class="panel-head"><h3>我的课程</h3><span class="meta">点击查看学员与讨论</span></div>
            <div class="tch-course-list">
              <button
                v-for="c in overview.courses" :key="c.slug"
                class="tch-course" :class="{ active: selected === c.slug }"
                @click="openCourse(c.slug)"
              >
                <div class="tch-course-head">
                  <div>
                    <div class="tch-course-title">{{ c.title }}</div>
                    <div class="tch-course-sub">{{ c.slug }} · {{ c.badge }}</div>
                  </div>
                  <span class="tag coral">{{ c.lessons }} 节</span>
                </div>
                <p class="tch-course-desc">{{ c.desc }}</p>
                <div class="tch-course-foot">
                  <span><Icon name="users" size="sm" /> {{ c.students }} 名学员</span>
                  <span><Icon name="mail" size="sm" /> {{ c.messages }} 条讨论</span>
                  <span class="tch-pct">{{ c.avgProgress }}%</span>
                </div>
                <div class="tch-progress"><span :style="{ width: `${c.avgProgress}%` }"></span></div>
              </button>
            </div>
          </div>

          <div class="panel">
            <div class="panel-head"><h3>最近讨论</h3><span class="meta">最新 6 条</span></div>
            <div v-if="!overview.recentMessages.length" class="state-block">还没有学员留言</div>
            <div v-else class="tch-recent">
              <div v-for="(m, i) in overview.recentMessages" :key="i" class="tch-recent-row">
                <span class="tch-avatar">{{ (m.name || '学').charAt(0) }}</span>
                <div class="tch-recent-main">
                  <div class="tch-recent-head">
                    <b>{{ m.name }}</b>
                    <button class="tch-link" @click="jumpToCourse(m.course)">{{ m.courseTitle }}</button>
                  </div>
                  <p class="tch-recent-text">{{ m.text }}</p>
                  <div class="tch-recent-time">{{ m.time }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ===== 课程详情：学员名单 + 讨论区回复 ===== -->
        <div id="teacher-detail" class="tch-detail">
          <div v-if="detailLoading" class="state-block loading">正在加载课程详情…</div>
          <template v-else-if="detail">
            <div class="panel">
              <div class="panel-head">
                <h3>{{ detail.course.title }} · 学员名单</h3>
                <span class="meta">{{ detail.students.length }} 人</span>
              </div>
              <div v-if="!detail.students.length" class="state-block">还没有学员报名这门课程</div>
              <div v-else class="tch-table-wrap">
                <table class="tch-table">
                  <thead>
                    <tr><th>学员</th><th>账号</th><th>水平 · 目标</th><th>进度</th><th>完成课时</th><th>最近登录</th></tr>
                  </thead>
                  <tbody>
                    <tr v-for="s in detail.students" :key="s.id">
                      <td>
                        <div class="tch-user-cell">
                          <span class="tch-avatar">{{ (s.name || '学').charAt(0) }}</span>
                          <span class="tch-user-name">{{ s.name }}</span>
                        </div>
                      </td>
                      <td class="tch-muted">{{ s.account }}</td>
                      <td class="tch-muted">{{ s.level || '—' }} · {{ s.target || '未设置' }}</td>
                      <td>
                        <div class="tch-mini"><span :style="{ width: `${s.progress}%` }"></span></div>
                        <span class="tch-muted">{{ s.progress }}%</span>
                      </td>
                      <td>{{ s.completedLessons }} 节</td>
                      <td class="tch-muted">{{ s.lastLogin || '从未登录' }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <div class="panel">
              <div class="panel-head"><h3>课程讨论区</h3><span class="meta">以教师身份回复</span></div>
              <div v-if="!detail.messages.length" class="state-block">讨论区还没有留言</div>
              <div v-else class="tch-msgs">
                <div v-for="(m, i) in detail.messages" :key="i" class="tch-msg" :class="{ mine: m.mine }">
                  <span class="tch-avatar" :class="{ teacher: m.role === 'teacher' }">{{ (m.name || '学').charAt(0) }}</span>
                  <div class="tch-msg-main">
                    <div class="tch-msg-head">
                      <b>{{ m.name }}</b>
                      <span v-if="m.role === 'teacher'" class="tch-tag">教师</span>
                      <span class="tch-muted">{{ m.time }}</span>
                    </div>
                    <p class="tch-msg-text">{{ m.text }}</p>
                  </div>
                </div>
              </div>
              <div class="tch-reply">
                <textarea
                  v-model="msg" class="tch-textarea" rows="3" maxlength="500"
                  placeholder="回复学员的问题，给出下一步练习建议…"
                  @keydown.ctrl.enter="sendReply"
                ></textarea>
                <div class="tch-reply-foot">
                  <span class="tch-muted">{{ msg.length }}/500 · Ctrl + Enter 快速发送</span>
                  <button class="btn btn-ink" :disabled="sending || !msg.trim()" @click="sendReply">
                    {{ sending ? '发送中…' : '发布回复' }}
                  </button>
                </div>
              </div>
            </div>
          </template>
        </div>
      </template>
    </template>
  </section>
</template>

<style scoped>
/* ===== 页面头部与概览指标卡 ===== */
.teacher-view {
  padding-top: 24px;
}
.tch-pill {
  background: var(--teal-dark);
  color: #fff;
  border-color: var(--teal-dark);
}
.tch-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 16px;
}
.tch-card {
  padding: 18px 19px;
}
.tch-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
  font-weight: 700;
  color: var(--muted);
  letter-spacing: 0.02em;
}
.tch-num {
  font-family: Georgia, "Microsoft YaHei UI", serif;
  font-size: 32px;
  line-height: 1.15;
  margin: 10px 0 6px;
}
.tch-meta {
  font-size: 11px;
  color: var(--muted);
  line-height: 1.6;
}
/* ===== 我的课程 / 最近讨论双栏 ===== */
.tch-cols {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}
.tch-course-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.tch-course {
  text-align: left;
  padding: 14px 15px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: #fff;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}
.tch-course:hover {
  border-color: var(--muted-2);
}
.tch-course.active {
  border-color: var(--teal);
  background: var(--teal-soft);
}
.tch-course-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}
.tch-course-title {
  font-size: 13px;
  font-weight: 700;
}
.tch-course-sub {
  font-size: 10.5px;
  color: var(--muted);
  margin-top: 2px;
}
.tch-course-desc {
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--muted);
  margin: 8px 0 10px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.tch-course-foot {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 10.5px;
  color: var(--muted);
}
.tch-course-foot span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.tch-pct {
  margin-left: auto;
  color: var(--teal-dark);
  font-weight: 700;
}
.tch-progress {
  height: 5px;
  border-radius: 3px;
  background: var(--paper-2);
  overflow: hidden;
  margin-top: 9px;
}
.tch-progress span {
  display: block;
  height: 100%;
  background: var(--teal);
}
.tch-recent {
  display: flex;
  flex-direction: column;
}
.tch-recent-row {
  display: flex;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid var(--line-2);
}
.tch-recent-row:last-child {
  border-bottom: none;
}
.tch-avatar {
  flex: 0 0 auto;
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: var(--paper-2);
  color: var(--muted);
  font-size: 12px;
  font-weight: 700;
}
.tch-avatar.teacher {
  background: var(--teal-soft);
  color: var(--teal-dark);
}
.tch-recent-main {
  flex: 1;
  min-width: 0;
}
.tch-recent-head {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}
.tch-recent-head b {
  font-size: 12px;
}
.tch-link {
  border: none;
  background: none;
  padding: 0;
  font-size: 10px;
  color: var(--teal-dark);
  background: var(--teal-soft);
  border-radius: 999px;
  padding: 2px 8px;
  cursor: pointer;
}
.tch-recent-text {
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--muted);
  margin-top: 4px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.tch-recent-time {
  font-size: 10px;
  color: var(--muted);
  margin-top: 4px;
}
/* ===== 课程详情：学员表格 / 讨论区 / 回复框 ===== */
.tch-detail {
  display: flex;
  flex-direction: column;
  gap: 16px;
  scroll-margin-top: 20px;
}
.tch-table-wrap {
  overflow-x: auto;
}
.tch-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 700px;
}
.tch-table th {
  text-align: left;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: var(--muted);
  text-transform: uppercase;
  padding: 10px 8px;
  border-bottom: 1px solid var(--line);
}
.tch-table td {
  padding: 11px 8px;
  font-size: 12px;
  border-bottom: 1px solid var(--line-2);
  vertical-align: middle;
}
.tch-table tbody tr:hover {
  background: var(--paper-2);
}
.tch-user-cell {
  display: flex;
  align-items: center;
  gap: 9px;
}
.tch-user-name {
  font-size: 12px;
  font-weight: 700;
}
.tch-muted {
  color: var(--muted);
  font-size: 10.5px;
}
.tch-mini {
  width: 90px;
  height: 6px;
  border-radius: 3px;
  background: var(--paper-2);
  overflow: hidden;
  margin-bottom: 4px;
}
.tch-mini span {
  display: block;
  height: 100%;
  background: var(--teal);
}
.tch-msgs {
  display: flex;
  flex-direction: column;
  max-height: 340px;
  overflow-y: auto;
}
.tch-msg {
  display: flex;
  gap: 10px;
  padding: 11px 0;
  border-bottom: 1px solid var(--line-2);
}
.tch-msg:last-child {
  border-bottom: none;
}
.tch-msg.mine {
  background: var(--teal-soft);
  margin: 0 -12px;
  padding: 11px 12px;
  border-radius: 10px;
}
.tch-msg-main {
  flex: 1;
  min-width: 0;
}
.tch-msg-head {
  display: flex;
  align-items: center;
  gap: 7px;
  flex-wrap: wrap;
}
.tch-msg-head b {
  font-size: 12px;
}
.tch-tag {
  font-size: 9.5px;
  font-weight: 600;
  color: var(--teal-dark);
  background: var(--teal-soft);
  border-radius: 999px;
  padding: 2px 7px;
}
.tch-msg-text {
  font-size: 12px;
  line-height: 1.7;
  color: var(--muted);
  margin-top: 4px;
  white-space: pre-wrap;
  word-break: break-word;
}
.tch-reply {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px dashed var(--line);
}
.tch-textarea {
  width: 100%;
  padding: 11px 13px;
  font-size: 12.5px;
  line-height: 1.65;
  font-family: inherit;
  color: var(--ink);
  border: 1px solid var(--line);
  border-radius: 11px;
  background: #fff;
  resize: vertical;
  outline: none;
}
.tch-textarea:focus {
  border-color: var(--muted-2);
}
.tch-reply-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 10px;
}
.tch-reply-foot .btn {
  height: 36px;
  padding: 0 18px;
  font-size: 12px;
}
@media (max-width: 1180px) {
  .tch-grid {
    grid-template-columns: 1fr 1fr;
  }
  .tch-cols {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 720px) {
  .tch-grid {
    grid-template-columns: 1fr;
  }
}
</style>
