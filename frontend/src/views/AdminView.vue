<!--
  文件：AdminView.vue
  职责：后台管理页，管理员可见运营概览、学习报告（勾选学员导出 Word）、用户/课程/社区管理；普通学员仅见词书管理（导入/追加/删除）
  路由：/app/admin
  关键区块：Tab 切换、运营概览、学习报告导出、用户管理、课程管理、词书管理（CSV 导入/追加）、社区治理
-->
<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { del, get, getToken, patch, post } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const auth = useAuthStore()
const isAdmin = computed(() => auth.user?.role === 'admin')
const tab = ref(auth.user?.role === 'admin' ? 'overview' : 'books')
const loading = ref(false)
const error = ref('')
const notice = ref('')

const overview = ref(null)
const users = ref([])
const courses = ref([])
const teachers = ref([])
const posts = ref([])
const books = ref([])
const learning = ref(null)
const exporting = ref(false)
const selectedIds = ref([])
const resetInfo = ref(null)

const search = ref('')
const roleFilter = ref('')

// ---- Tab 配置（管理员全量 / 学员仅词书管理） ----
const TABS = [
  { key: 'overview', label: '运营概览', icon: 'chart' },
  { key: 'report', label: '学习报告', icon: 'chart' },
  { key: 'users', label: '用户管理', icon: 'users' },
  { key: 'courses', label: '课程管理', icon: 'book' },
  { key: 'books', label: '词书管理', icon: 'layers' },
  { key: 'community', label: '社区治理', icon: 'mail' }
]

const visibleTabs = computed(() => (isAdmin.value ? TABS : TABS.filter((t) => t.key === 'books')))

// ---- 学习报告：学员勾选 ----
const studentRows = computed(() => (learning.value?.rows || []).filter((row) => row.role === 'student'))
const allStudentsSelected = computed(
  () => studentRows.value.length > 0 && studentRows.value.every((row) => selectedIds.value.includes(row.id))
)
const someStudentsSelected = computed(
  () => studentRows.value.some((row) => selectedIds.value.includes(row.id)) && !allStudentsSelected.value
)

function toggleAllStudents(event) {
  selectedIds.value = event.target.checked ? studentRows.value.map((row) => row.id) : []
}

const trendMax = computed(() => {
  const list = overview.value?.signupTrend || []
  return Math.max(1, ...list.map((d) => d.count))
})

onMounted(load)

// ---- 数据获取：按当前 Tab 加载 ----
async function load() {
  loading.value = true
  error.value = ''
  try {
    if (tab.value === 'overview') overview.value = await get('/admin/overview')
    if (tab.value === 'report') {
      learning.value = await get('/admin/learning-report')
      selectedIds.value = (learning.value.rows || []).filter((row) => row.role === 'student').map((row) => row.id)
    }
    if (tab.value === 'users') users.value = await fetchUsers()
    if (tab.value === 'courses') {
      const [courseList, teacherList] = await Promise.all([get('/admin/courses'), get('/admin/teachers')])
      courses.value = courseList
      teachers.value = teacherList
    }
    if (tab.value === 'community') posts.value = await get('/admin/posts')
    if (tab.value === 'books') books.value = await get('/admin/books')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

// ---- 用户管理：搜索 / 角色 / 停用 ----
function fetchUsers() {
  const params = new URLSearchParams()
  if (search.value.trim()) params.set('q', search.value.trim())
  if (roleFilter.value) params.set('role', roleFilter.value)
  const qs = params.toString()
  return get(`/admin/users${qs ? `?${qs}` : ''}`)
}

function switchTab(key) {
  if (tab.value === key) return
  tab.value = key
  notice.value = ''
  load()
}

async function submitSearch() {
  if (tab.value !== 'users') return
  loading.value = true
  error.value = ''
  try {
    users.value = await fetchUsers()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function changeRole(user, role) {
  if (user.role === role) return
  try {
    const data = await patch(`/admin/users/${user.id}`, { role })
    Object.assign(user, data.user)
    notice.value = `已把 ${user.name} 的角色改为${role === 'teacher' ? '教师' : '学员'}`
  } catch (e) {
    error.value = e.message
    await submitSearch()
  }
}

async function toggleActive(user) {
  try {
    const data = await patch(`/admin/users/${user.id}`, { active: !user.active })
    Object.assign(user, data.user)
    notice.value = `${user.name} 已${user.active ? '恢复' : '停用'}`
  } catch (e) {
    error.value = e.message
  }
}

// ---- 课程 / 社区 / 词书管理操作 ----
async function assignTeacher(course, teacherId) {
  try {
    const data = await patch(`/admin/courses/${course.slug}`, { teacherId: teacherId || null })
    Object.assign(course, { teacherId: data.teacherId, teacher: data.teacher, teacherAccount: data.teacherAccount })
    notice.value = data.teacherId
      ? `已把「${course.title}」分配给 ${data.teacher}`
      : `已清空「${course.title}」的授课教师`
  } catch (e) {
    error.value = e.message
  }
}

async function removePost(post) {
  try {
    await del(`/admin/posts/${post.id}`)
    posts.value = posts.value.filter((item) => item.id !== post.id)
    notice.value = '留言已删除'
  } catch (e) {
    error.value = e.message
  }
}

async function removeBook(book) {
  if (!window.confirm(`确定删除词书「${book.name}」吗？\n该词书下的 ${book.words} 个词条及相关学习记录会一并删除，且不可恢复。`)) return
  error.value = ''
  notice.value = ''
  try {
    await del(`/admin/books/${book.id}`)
    books.value = books.value.filter((item) => item.id !== book.id)
    notice.value = `词书「${book.name}」已删除`
  } catch (e) {
    error.value = e.message
  }
}

// ---- 重置用户密码 ----
async function resetUserPassword(user) {
  error.value = ''
  notice.value = ''
  try {
    resetInfo.value = await post(`/admin/users/${user.id}/reset-password`, {})
  } catch (e) {
    error.value = e.message
  }
}

async function copyPassword() {
  try {
    await navigator.clipboard.writeText(resetInfo.value.password)
    notice.value = '临时密码已复制到剪贴板'
  } catch {
    notice.value = '复制失败，请手动记录临时密码'
  }
}

// ---- 词书导入（CSV 解析 + 上传） ----
const bookForm = reactive({ name: '', id: '', en: '', tag: '', tone: 'teal', desc: '', words: [] })
const importFileName = ref('')
const importing = ref(false)
const fileEl = ref(null)

const toneOptions = [
  { value: 'teal', label: '青绿 teal' },
  { value: 'lime', label: '青柠 lime' },
  { value: 'violet', label: '紫罗兰 violet' },
  { value: 'amber', label: '琥珀 amber' },
  { value: 'sky', label: '天蓝 sky' },
  { value: 'rose', label: '玫瑰 rose' }
]

function resetBookForm() {
  bookForm.name = ''
  bookForm.id = ''
  bookForm.en = ''
  bookForm.tag = ''
  bookForm.tone = 'teal'
  bookForm.desc = ''
  bookForm.words = []
  importFileName.value = ''
  if (fileEl.value) fileEl.value.value = ''
}

function splitCsvLine(line) {
  const cells = []
  let current = ''
  let quoted = false
  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i]
    if (quoted) {
      if (ch === '"') {
        if (line[i + 1] === '"') {
          current += '"'
          i += 1
        } else {
          quoted = false
        }
      } else {
        current += ch
      }
    } else if (ch === '"') {
      quoted = true
    } else if (ch === ',') {
      cells.push(current)
      current = ''
    } else {
      current += ch
    }
  }
  cells.push(current)
  return cells.map((cell) => cell.trim())
}

function parseCsv(text) {
  const lines = text.split(/\r?\n/).filter((line) => line.trim())
  if (!lines.length) throw new Error('文件内容为空')
  const headers = splitCsvLine(lines[0]).map((h) => h.toLowerCase())
  if (!headers.includes('word') || !headers.includes('meaning')) {
    throw new Error('CSV 表头需包含 word 和 meaning')
  }
  return lines.slice(1).map((line) => {
    const cells = splitCsvLine(line)
    const item = {}
    headers.forEach((key, index) => {
      if (cells[index] !== undefined && cells[index] !== '') item[key] = cells[index]
    })
    return item
  })
}

async function onFileChange(event) {
  const file = event.target.files && event.target.files[0]
  if (!file) return
  error.value = ''
  notice.value = ''
  importFileName.value = file.name
  try {
    const text = await file.text()
    if (file.name.toLowerCase().endsWith('.csv')) {
      const words = parseCsv(text)
      bookForm.words = words
      if (!bookForm.name) bookForm.name = file.name.replace(/\.csv$/i, '').slice(0, 32)
      notice.value = `已解析 ${words.length} 个词条，确认信息后点击导入`
      return
    }
    let data = null
    try {
      data = JSON.parse(text)
    } catch {
      throw new Error('JSON 解析失败，请检查文件格式')
    }
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      throw new Error('JSON 根节点必须是对象')
    }
    if (!Array.isArray(data.words)) throw new Error('JSON 中缺少 words 数组')
    bookForm.name = String(data.name || bookForm.name || '').slice(0, 32)
    bookForm.id = data.id ? String(data.id) : ''
    bookForm.en = data.en || ''
    bookForm.tag = data.tag || ''
    bookForm.desc = data.desc || ''
    bookForm.tone = data.tone || 'teal'
    bookForm.words = data.words
    notice.value = `已解析 ${bookForm.words.length} 个词条，确认信息后点击导入`
  } catch (e) {
    bookForm.words = []
    error.value = `文件解析失败：${e.message}`
  }
}

async function submitImport() {
  if (importing.value) return
  error.value = ''
  notice.value = ''
  if (!bookForm.name.trim()) {
    error.value = '请填写词书名称'
    return
  }
  if (!bookForm.words.length) {
    error.value = '请先上传 JSON 或 CSV 词书文件'
    return
  }
  importing.value = true
  try {
    const data = await post('/admin/books/import', {
      name: bookForm.name.trim(),
      id: bookForm.id.trim() || undefined,
      en: bookForm.en.trim(),
      tag: bookForm.tag.trim(),
      desc: bookForm.desc.trim(),
      tone: bookForm.tone,
      words: bookForm.words
    })
    books.value = await get('/admin/books')
    notice.value = `词书「${data.book.name}」导入成功，共写入 ${data.created} 个词条`
    resetBookForm()
  } catch (e) {
    error.value = e.message
  } finally {
    importing.value = false
  }
}

// ---- 词书追加词条 ----
const appendBookId = ref('')
const appendFileName = ref('')
const appendWords = ref([])
const appendFileEl = ref(null)
const appending = ref(false)

function resetAppendForm() {
  appendFileName.value = ''
  appendWords.value = []
  if (appendFileEl.value) appendFileEl.value.value = ''
}

async function onAppendFileChange(event) {
  const file = event.target.files && event.target.files[0]
  if (!file) return
  error.value = ''
  notice.value = ''
  appendFileName.value = file.name
  appendWords.value = []
  try {
    const text = await file.text()
    if (file.name.toLowerCase().endsWith('.csv')) {
      appendWords.value = parseCsv(text)
    } else {
      let data = null
      try {
        data = JSON.parse(text)
      } catch {
        throw new Error('JSON 解析失败，请检查文件格式')
      }
      const list = Array.isArray(data) ? data : data && data.words
      if (!Array.isArray(list)) throw new Error('JSON 中缺少 words 数组')
      appendWords.value = list
    }
    if (!appendWords.value.length) throw new Error('文件内容为空')
    notice.value = `已解析 ${appendWords.value.length} 个词条，选择目标词书后点击追加`
  } catch (e) {
    appendWords.value = []
    error.value = `文件解析失败：${e.message}`
  }
}

async function submitAppend() {
  if (appending.value) return
  error.value = ''
  notice.value = ''
  if (!appendBookId.value) {
    error.value = '请选择要追加词条的词书'
    return
  }
  if (!appendWords.value.length) {
    error.value = '请先上传 JSON 或 CSV 词条文件'
    return
  }
  appending.value = true
  try {
    const data = await post(`/admin/books/${appendBookId.value}/words/import`, { words: appendWords.value })
    books.value = await get('/admin/books')
    const extra = data.skipped ? `，跳过 ${data.skipped} 个重复词条` : ''
    notice.value = `已向「${data.book.name}」追加 ${data.added} 个词条${extra}，现共 ${data.book.words} 个词条`
    resetAppendForm()
  } catch (e) {
    error.value = e.message
  } finally {
    appending.value = false
  }
}

const roleLabel = { student: '学员', teacher: '教师', admin: '管理员' }

// ---- 学习报告导出 Word ----
async function downloadLearningDocx() {
  if (exporting.value) return
  exporting.value = true
  error.value = ''
  try {
    const token = getToken()
    const params = new URLSearchParams()
    if (selectedIds.value.length) params.set('userIds', selectedIds.value.join(','))
    else params.set('role', 'student')
    const res = await fetch(`/api/admin/learning-report/export?${params.toString()}`, {
      headers: token ? { Authorization: `Token ${token}` } : {}
    })
    if (!res.ok) {
      let message = `导出失败（${res.status}）`
      try {
        const data = await res.json()
        if (data?.detail) message = data.detail
      } catch {
        // 非 JSON 错误响应，保留默认提示
      }
      throw new Error(message)
    }
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const now = new Date()
    const stamp = `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}`
    const link = document.createElement('a')
    link.href = url
    const selectedNames = studentRows.value.filter((row) => selectedIds.value.includes(row.id))
    const scope = selectedNames.length === 1
      ? `${selectedNames[0].name}_学习情况报告`
      : `学员学习情况报告_已选${selectedNames.length}人`
    link.download = `${scope}_${stamp}.docx`
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
    notice.value = 'Word 文档已开始下载'
  } catch (e) {
    error.value = e.message
  } finally {
    exporting.value = false
  }
}
</script>

<template>
  <section class="view admin-view">
    <div class="page-head">
      <div>
        <div class="eyebrow">{{ isAdmin ? 'ADMIN CONSOLE' : 'BOOK MANAGER' }}</div>
        <h1 v-if="isAdmin">后台管理，<b>看清全局。</b></h1>
        <h1 v-else>词书管理，<b>随取随用。</b></h1>
        <p class="sub" v-if="isAdmin">用户与权限、课程运行、学习数据、社区内容与消息队列，都在这里。</p>
        <p class="sub" v-else>导入、追加或删除词库词书，导入后即可在词汇页选择学习。</p>
      </div>
      <span class="pill admin-pill"><Icon :name="isAdmin ? 'shield' : 'layers'" size="sm" /> {{ isAdmin ? '管理员权限' : '词书管理员' }}</span>
    </div>

    <!-- ===== Tab 切换栏 ===== -->
    <div class="adm-tabs">
      <button
        v-for="t in visibleTabs" :key="t.key" class="adm-tab" :class="{ active: tab === t.key }"
        @click="switchTab(t.key)"
      ><Icon :name="t.icon" size="sm" /> {{ t.label }}</button>
    </div>

    <div v-if="error" class="form-alert" role="alert">{{ error }}</div>
    <div v-if="notice" class="form-alert ok" role="status">{{ notice }}</div>

    <div v-if="loading && !overview && !users.length && !courses.length && !books.length" class="state-block loading">正在加载后台数据…</div>

    <!-- ===== 运营概览 ===== -->
    <template v-else-if="tab === 'overview' && overview">
      <div class="adm-grid">
        <article class="panel adm-card">
          <div class="adm-card-top"><span>用户总数</span><Icon name="users" size="sm" /></div>
          <div class="adm-num">{{ overview.users.total }}</div>
          <div class="adm-meta">学员 {{ overview.users.students }} · 教师 {{ overview.users.teachers }} · 管理员 {{ overview.users.admins }}</div>
          <div class="adm-foot">近 7 天新增 {{ overview.users.new7d }}，活跃 {{ overview.users.active7d }}</div>
        </article>
        <article class="panel adm-card">
          <div class="adm-card-top"><span>学习规模</span><Icon name="book" size="sm" /></div>
          <div class="adm-num">{{ overview.learning.enrollments }}</div>
          <div class="adm-meta">课程报名数 · 完成课时 {{ overview.learning.lessonsCompleted }}</div>
          <div class="adm-foot">已学词汇 {{ overview.learning.wordsLearned }} 个</div>
        </article>
        <article class="panel adm-card">
          <div class="adm-card-top"><span>口语练习</span><Icon name="mic" size="sm" /></div>
          <div class="adm-num">{{ overview.learning.speakingAttempts }}</div>
          <div class="adm-meta">累计跟读次数</div>
          <div class="adm-foot">全站平均分 {{ overview.learning.avgScore }}</div>
        </article>
        <article class="panel adm-card" :class="{ warn: overview.mq.failed > 0 }">
          <div class="adm-card-top"><span>消息队列</span><Icon name="layers" size="sm" /></div>
          <div class="adm-num">{{ overview.mq.pending }}</div>
          <div class="adm-meta">待处理任务 · 失败 {{ overview.mq.failed }}</div>
          <div class="adm-foot">今日已完成 {{ overview.mq.doneToday }}</div>
        </article>
      </div>

      <div class="adm-cols">
        <div class="panel">
          <div class="panel-head"><h3>近 7 天注册</h3><span class="meta">单位：人</span></div>
          <div class="adm-bars">
            <div v-for="d in overview.signupTrend" :key="d.date" class="adm-bar-col">
              <div class="adm-bar-count">{{ d.count }}</div>
              <div class="adm-bar" :style="{ height: `${Math.max(6, Math.round(d.count / trendMax * 100))}%` }"></div>
              <div class="adm-bar-label">{{ d.date }}</div>
            </div>
          </div>
        </div>
        <div class="panel">
          <div class="panel-head"><h3>内容资产</h3><span class="meta">全站</span></div>
          <div class="adm-assets">
            <div><span>课程</span><b>{{ overview.content.courses }}</b></div>
            <div><span>课时</span><b>{{ overview.content.lessons }}</b></div>
            <div><span>词书 / 词条</span><b>{{ overview.content.books }} / {{ overview.content.words }}</b></div>
            <div><span>小组 / 留言</span><b>{{ overview.content.groups }} / {{ overview.content.posts }}</b></div>
          </div>
          <div class="panel-head" style="margin:18px 0 10px"><h3 style="font-size:14px">最近注册</h3></div>
          <div class="adm-recent">
            <div v-for="u in overview.recentUsers" :key="u.id" class="adm-recent-row">
              <span class="adm-avatar">{{ (u.name || 'U').charAt(0) }}</span>
              <div class="adm-recent-main">
                <div class="adm-recent-name">{{ u.name }} <em>{{ roleLabel[u.role] || u.role }}</em></div>
                <div class="adm-recent-account">{{ u.account }}</div>
              </div>
              <span class="adm-recent-time">{{ u.dateJoined }}</span>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- ===== 学习报告（勾选学员导出 Word） ===== -->
    <div v-else-if="tab === 'report'" class="panel">
      <div class="panel-head">
        <h3>学习情况汇总</h3>
        <span class="meta">共 {{ learning?.totalUsers || 0 }} 名用户 · 生成于 {{ learning?.generatedAt || '—' }}</span>
      </div>
      <div class="adm-toolbar">
        <span class="adm-meta">勾选学员后可下载为可编辑的 Word 文档，支持单选或多选</span>
        <span class="adm-meta" style="margin-left:auto">已选 {{ selectedIds.length }} / {{ studentRows.length }} 名学员</span>
        <button class="adm-btn" :disabled="exporting || !learning || !selectedIds.length" @click="downloadLearningDocx">
          {{ exporting ? '正在导出…' : '下载 Word' }}
        </button>
      </div>
      <div v-if="!learning" class="state-block loading">正在汇总学习数据…</div>
      <div v-else-if="!learning.rows.length" class="state-block">暂无用户数据</div>
      <div v-else class="adm-table-wrap">
        <table class="adm-table">
          <thead>
            <tr><th class="adm-check-col"><input type="checkbox" :checked="allStudentsSelected" :indeterminate.prop="someStudentsSelected" :disabled="!studentRows.length" aria-label="全选学员" @change="toggleAllStudents"></th><th>用户</th><th>角色</th><th>水平</th><th>已学词</th><th>学习时长</th><th>答题正确率</th><th>完成课时</th><th>跟读</th><th>最近活跃</th></tr>
          </thead>
          <tbody>
            <tr v-for="r in learning.rows" :key="r.id">
              <td class="adm-check-col">
                <input v-if="r.role === 'student'" type="checkbox" :value="r.id" v-model="selectedIds" :aria-label="`选择 ${r.name}`">
              </td>
              <td>
                <div class="adm-user-cell">
                  <span class="adm-avatar">{{ (r.name || 'U').charAt(0) }}</span>
                  <div><div class="adm-recent-name">{{ r.name }}</div><div class="adm-recent-account">{{ r.account }}</div></div>
                </div>
              </td>
              <td>{{ roleLabel[r.role] }}</td>
              <td class="adm-muted">{{ r.level || '—' }}</td>
              <td>{{ r.learnedWords }}</td>
              <td>{{ r.studyMinutes }} 分钟</td>
              <td>{{ r.answered ? `${r.accuracy}%` : '—' }}</td>
              <td>{{ r.lessonsCompleted }}<span class="adm-muted"> / {{ r.enrollments }} 门</span></td>
              <td>{{ r.speakingAttempts }} 次<span class="adm-muted"> · {{ r.speakingAvg }} 分</span></td>
              <td class="adm-muted">{{ r.lastActive || '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ===== 用户管理 ===== -->
    <div v-else-if="tab === 'users'" class="panel">
      <div class="adm-toolbar">
        <input v-model="search" class="adm-input" placeholder="搜索邮箱或昵称，回车确认" @keyup.enter="submitSearch">
        <select v-model="roleFilter" class="adm-select" @change="submitSearch">
          <option value="">全部角色</option>
          <option value="student">学员</option>
          <option value="teacher">教师</option>
          <option value="admin">管理员</option>
        </select>
        <button class="adm-btn" @click="submitSearch">搜索</button>
        <span class="adm-meta" style="margin-left:auto">共 {{ users.length }} 条（最多显示 60 条）</span>
      </div>
      <div v-if="!users.length" class="state-block">没有符合条件的用户</div>
      <div v-else class="adm-table-wrap">
        <table class="adm-table">
          <thead>
            <tr><th>用户</th><th>角色</th><th>水平 · 目标</th><th>已学词</th><th>报名</th><th>最近登录</th><th>状态</th><th>操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td>
                <div class="adm-user-cell">
                  <span class="adm-avatar">{{ (u.name || 'U').charAt(0) }}</span>
                  <div><div class="adm-recent-name">{{ u.name }}</div><div class="adm-recent-account">{{ u.account }}</div></div>
                </div>
              </td>
              <td>
                <select
                  class="adm-select sm" :value="u.role" :disabled="u.staff || u.id === auth.user?.id"
                  @change="changeRole(u, $event.target.value)"
                >
                  <option value="student">学员</option>
                  <option value="teacher">教师</option>
                  <option v-if="u.role === 'admin'" value="admin">管理员</option>
                </select>
              </td>
              <td class="adm-muted">{{ u.level || '—' }} · {{ u.target || '未设置' }}</td>
              <td>{{ u.learnedWords }}</td>
              <td>{{ u.enrollments }}</td>
              <td class="adm-muted">{{ u.lastLogin || '从未登录' }}</td>
              <td>
                <button
                  class="adm-status" :class="{ off: !u.active }"
                  :disabled="u.staff || u.id === auth.user?.id"
                  @click="toggleActive(u)"
                >{{ u.active ? '正常' : '已停用' }}</button>
              </td>
              <td>
                <button
                  class="adm-btn sm"
                  :disabled="u.staff || u.id === auth.user?.id"
                  @click="resetUserPassword(u)"
                >重置密码</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ===== 课程管理 ===== -->
    <div v-else-if="tab === 'courses'" class="panel">
      <div class="panel-head"><h3>课程运行情况</h3><span class="meta">按学习人数排序</span></div>
      <div class="adm-table-wrap">
        <table class="adm-table">
          <thead>
            <tr><th>课程</th><th>授课教师（可分配）</th><th>课时</th><th>学习人数</th><th>报名</th><th>平均进度</th></tr>
          </thead>
          <tbody>
            <tr v-for="c in courses" :key="c.slug">
              <td>
                <div class="adm-recent-name">{{ c.title }}</div>
                <div class="adm-recent-account">{{ c.slug }} · {{ c.badge }}</div>
              </td>
              <td>
                <select class="adm-select sm" :value="c.teacherId || ''" @change="assignTeacher(c, $event.target.value)">
                  <option value="">未分配</option>
                  <option v-for="t in teachers" :key="t.id" :value="t.id">{{ t.name }}（{{ t.account }}）</option>
                </select>
                <div v-if="c.teacherAccount" class="adm-recent-account">{{ c.teacherAccount }}</div>
              </td>
              <td>{{ c.lessons }}</td>
              <td>{{ c.learners }}</td>
              <td>{{ c.enrollments }}</td>
              <td>
                <div class="adm-progress"><span :style="{ width: `${c.avgProgress}%` }"></span></div>
                <span class="adm-muted">{{ c.avgProgress }}%</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ===== 词书管理（导入 / 追加 / 删除） ===== -->
    <div v-else-if="tab === 'books'" class="panel">
      <div class="panel-head"><h3>词书库</h3><span class="meta">共 {{ books.length }} 本 · 支持 JSON / CSV 导入</span></div>

      <div class="adm-import">
        <div class="adm-import-head">
          <b>导入新词书</b>
          <span class="adm-muted">单次最多 500 个词条，导入后学员可在词汇页选择该词书</span>
        </div>
        <div class="adm-import-grid">
          <input v-model="bookForm.name" class="adm-input" maxlength="32" placeholder="词书名称 *（如：雅思核心词汇）">
          <input v-model="bookForm.id" class="adm-input" maxlength="32" placeholder="词书 ID（可选，小写字母/数字/短横线）">
          <input v-model="bookForm.en" class="adm-input" maxlength="64" placeholder="英文名（可选）">
          <input v-model="bookForm.tag" class="adm-input" maxlength="64" placeholder="标签（可选，如：IELTS 高频）">
          <select v-model="bookForm.tone" class="adm-select">
            <option v-for="t in toneOptions" :key="t.value" :value="t.value">{{ t.label }}</option>
          </select>
          <input v-model="bookForm.desc" class="adm-input" placeholder="简介（可选）">
        </div>
        <div class="adm-import-file">
          <input ref="fileEl" class="adm-file" type="file" accept=".json,.csv,application/json,text/csv" @change="onFileChange">
          <span v-if="importFileName" class="adm-muted">{{ importFileName }} · 已解析 {{ bookForm.words.length }} 个词条</span>
          <button class="adm-btn" :disabled="importing || !bookForm.words.length" @click="submitImport">
            {{ importing ? '导入中…' : `导入${bookForm.words.length ? `（${bookForm.words.length} 词）` : ''}` }}
          </button>
          <button v-if="bookForm.words.length" class="adm-btn ghost" @click="resetBookForm">清空</button>
        </div>
        <p class="adm-muted import-hint">
          CSV 首行为表头，必须包含 word、meaning，可选 ipa / pos / en / example / cn / mnemonic / colloc / scene；
          JSON 根对象需包含 name 与 words 数组。
        </p>
      </div>

      <div class="adm-import">
        <div class="adm-import-head">
          <b>向已有词书追加词条</b>
          <span class="adm-muted">单次最多 500 个词条，重复的单词会自动跳过</span>
        </div>
        <div class="adm-import-grid">
          <select v-model="appendBookId" class="adm-select">
            <option value="">选择词书 *</option>
            <option v-for="b in books" :key="b.id" :value="b.id">{{ b.name }}（{{ b.id }} · {{ b.words }} 词）</option>
          </select>
        </div>
        <div class="adm-import-file">
          <input ref="appendFileEl" class="adm-file" type="file" accept=".json,.csv,application/json,text/csv" @change="onAppendFileChange">
          <span v-if="appendFileName" class="adm-muted">{{ appendFileName }} · 已解析 {{ appendWords.length }} 个词条</span>
          <button class="adm-btn" :disabled="appending || !appendWords.length || !appendBookId" @click="submitAppend">
            {{ appending ? '追加中…' : `追加${appendWords.length ? `（${appendWords.length} 词）` : ''}` }}
          </button>
          <button v-if="appendWords.length" class="adm-btn ghost" @click="resetAppendForm">清空</button>
        </div>
        <p class="adm-muted import-hint">
          支持 CSV（表头含 word、meaning）或 JSON（words 数组，根对象为数组亦可），其余字段与新建词书一致。
        </p>
      </div>

      <div v-if="!books.length" class="state-block">暂无词书</div>
      <div v-else class="adm-table-wrap">
        <table class="adm-table">
          <thead>
            <tr><th>词书</th><th>ID</th><th>英文名</th><th>标签</th><th>风格</th><th>词条数</th><th>简介</th><th>操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="b in books" :key="b.id">
              <td><div class="adm-recent-name">{{ b.name }}</div></td>
              <td class="adm-muted">{{ b.id }}</td>
              <td class="adm-muted">{{ b.en || '—' }}</td>
              <td class="adm-muted">{{ b.tag || '—' }}</td>
              <td><span class="adm-tag">{{ b.tone }}</span></td>
              <td>{{ b.words }}</td>
              <td class="adm-muted adm-desc-cell">{{ b.desc || '—' }}</td>
              <td><button class="adm-del" type="button" @click="removeBook(b)"><Icon name="logout" size="sm" /> 删除</button></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ===== 社区治理 ===== -->
    <div v-else-if="tab === 'community'" class="panel">
      <div class="panel-head"><h3>最新社区留言</h3><span class="meta">最近 30 条 · 可直接删除违规内容</span></div>
      <div v-if="!posts.length" class="state-block">暂无社区留言</div>
      <div v-else class="adm-posts">
        <div v-for="p in posts" :key="p.id" class="adm-post">
          <span class="adm-avatar">{{ (p.name || 'U').charAt(0) }}</span>
          <div class="adm-post-main">
            <div class="adm-post-head">
              <b>{{ p.name }}</b>
              <span class="adm-tag">{{ p.group }}</span>
              <span class="adm-muted">{{ p.createdAt }} · {{ p.likes }} 赞</span>
            </div>
            <p class="adm-post-text">{{ p.text }}</p>
          </div>
          <button class="adm-del" @click="removePost(p)"><Icon name="logout" size="sm" /> 删除</button>
        </div>
      </div>
    </div>

    <div v-if="resetInfo" class="adm-modal-mask" @click.self="resetInfo = null">
      <div class="panel adm-modal" role="dialog" aria-modal="true">
        <h3>临时密码已生成</h3>
        <p class="adm-muted">
          请把临时密码发给 <b>{{ resetInfo.name }}</b>（{{ resetInfo.account }}）。密码仅本次展示，用户可用它登录后自行修改。
        </p>
        <div class="adm-temp-pw">{{ resetInfo.password }}</div>
        <div class="adm-modal-actions">
          <button class="adm-btn" @click="copyPassword">复制密码</button>
          <button class="adm-btn ghost" @click="resetInfo = null">关闭</button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* ===== 页面框架与 Tab 栏 ===== */
.admin-view {
  padding-top: 24px;
}
.admin-pill {
  background: var(--ink);
  color: #fff;
  border-color: var(--ink);
}
.adm-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}
.adm-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 38px;
  padding: 0 15px;
  border-radius: 11px;
  border: 1px solid var(--line);
  background: #fff;
  color: var(--muted);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.adm-tab:hover {
  border-color: var(--muted-2);
}
.adm-tab.active {
  background: var(--ink);
  border-color: var(--ink);
  color: #fff;
}
/* ===== 概览指标卡与柱状图 ===== */
.adm-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 16px;
}
.adm-card {
  padding: 18px 19px;
}
.adm-card.warn {
  border-color: var(--coral);
  background: var(--coral-soft);
}
.adm-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
  font-weight: 700;
  color: var(--muted);
  letter-spacing: 0.02em;
}
.adm-num {
  font-family: Georgia, "Microsoft YaHei UI", serif;
  font-size: 32px;
  line-height: 1.15;
  margin: 10px 0 6px;
}
.adm-meta {
  font-size: 11px;
  color: var(--muted);
  line-height: 1.6;
}
.adm-foot {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed var(--line);
  font-size: 11px;
  color: var(--teal-dark);
  font-weight: 600;
}
.adm-cols {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 16px;
}
.adm-bars {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  height: 250px;
  padding-top: 8px;
}
.adm-bar-col {
  flex: 1;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
  gap: 5px;
}
.adm-bar-count {
  font-size: 10.5px;
  color: var(--muted);
}
.adm-bar {
  width: 100%;
  max-width: 34px;
  border-radius: 6px 6px 3px 3px;
  background: linear-gradient(180deg, var(--teal-dark), var(--teal));
  transition: height 0.3s;
}
.adm-bar-label {
  font-size: 10px;
  color: var(--muted);
}
.adm-assets {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.adm-assets > div {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--paper);
}
.adm-assets span {
  font-size: 11px;
  color: var(--muted);
}
.adm-assets b {
  font-size: 15px;
}
.adm-recent-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid var(--line-2);
}
.adm-recent-row:last-child {
  border-bottom: none;
}
.adm-avatar {
  flex: 0 0 auto;
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: var(--teal-soft);
  color: var(--teal-dark);
  font-size: 12px;
  font-weight: 700;
}
.adm-recent-main {
  flex: 1;
  min-width: 0;
}
.adm-recent-name {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 700;
}
.adm-recent-name em {
  font-style: normal;
  font-size: 9.5px;
  font-weight: 600;
  color: var(--teal-dark);
  background: var(--teal-soft);
  border-radius: 999px;
  padding: 2px 7px;
}
.adm-recent-account {
  font-size: 10.5px;
  color: var(--muted);
  word-break: break-all;
}
.adm-recent-time {
  font-size: 10px;
  color: var(--muted);
}
/* ===== 工具栏 / 表格 / 通用控件 ===== */
.adm-toolbar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}
.adm-input {
  width: 280px;
  height: 38px;
  padding: 0 13px;
  font-size: 12.5px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: #fff;
  outline: none;
}
.adm-input:focus {
  border-color: var(--muted-2);
}
.adm-select {
  height: 38px;
  padding: 0 10px;
  font-size: 12px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: #fff;
  color: var(--ink);
  outline: none;
}
.adm-select.sm {
  height: 30px;
  font-size: 11.5px;
}
.adm-btn {
  height: 38px;
  padding: 0 16px;
  border-radius: 10px;
  border: 1px solid var(--ink);
  background: var(--ink);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.adm-table-wrap {
  overflow-x: auto;
}
.adm-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 720px;
}
.adm-table th {
  text-align: left;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: var(--muted);
  text-transform: uppercase;
  padding: 10px 8px;
  border-bottom: 1px solid var(--line);
}
.adm-table td {
  padding: 11px 8px;
  font-size: 12px;
  border-bottom: 1px solid var(--line-2);
  vertical-align: middle;
}
.adm-table tbody tr:hover {
  background: var(--paper-2);
}
.adm-user-cell {
  display: flex;
  align-items: center;
  gap: 9px;
}
.adm-muted {
  color: var(--muted);
  font-size: 11px;
}
.adm-status {
  height: 26px;
  padding: 0 10px;
  border-radius: 999px;
  border: 1px solid var(--teal);
  background: var(--teal-soft);
  color: var(--teal-dark);
  font-size: 10.5px;
  font-weight: 700;
  cursor: pointer;
}
.adm-status.off {
  border-color: var(--coral);
  background: var(--coral-soft);
  color: var(--coral-dark);
}
.adm-status:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.adm-progress {
  width: 90px;
  height: 6px;
  border-radius: 3px;
  background: var(--paper-2);
  overflow: hidden;
  margin-bottom: 4px;
}
.adm-progress span {
  display: block;
  height: 100%;
  background: var(--teal);
}
/* ===== 社区帖子列表 ===== */
.adm-posts {
  display: flex;
  flex-direction: column;
}
.adm-post {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 13px 0;
  border-bottom: 1px solid var(--line-2);
}
.adm-post:last-child {
  border-bottom: none;
}
.adm-post-main {
  flex: 1;
  min-width: 0;
}
.adm-post-head {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.adm-post-head b {
  font-size: 12px;
}
.adm-tag {
  font-size: 9.5px;
  color: var(--teal-dark);
  background: var(--teal-soft);
  border-radius: 999px;
  padding: 2px 8px;
  font-weight: 600;
}
.adm-post-text {
  font-size: 12px;
  line-height: 1.7;
  color: var(--muted);
  margin-top: 4px;
}
.adm-del {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 28px;
  padding: 0 10px;
  font-size: 10.5px;
  color: var(--coral-dark);
  border: 1px solid var(--coral);
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
}
.adm-del:hover {
  background: var(--coral-soft);
}
.adm-btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.adm-btn.sm {
  height: 28px;
  padding: 0 10px;
  font-size: 10.5px;
  border-radius: 8px;
}
.adm-btn.ghost {
  background: #fff;
  color: var(--ink);
  border-color: var(--line);
}
/* ===== 词书导入区 ===== */
.adm-import {
  padding: 14px;
  margin-bottom: 16px;
  border: 1px dashed var(--line);
  border-radius: 12px;
  background: var(--paper);
}
.adm-import-head {
  display: flex;
  align-items: baseline;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.adm-import-head b {
  font-size: 12.5px;
}
.adm-import-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 10px;
}
.adm-import-grid .adm-input {
  width: 100%;
}
.adm-import-file {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.adm-file {
  max-width: 280px;
  font-size: 11.5px;
  color: var(--muted);
}
.import-hint {
  margin-top: 9px;
  line-height: 1.7;
}
.adm-desc-cell {
  max-width: 220px;
}
/* ===== 重置密码弹窗 ===== */
.adm-modal-mask {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: grid;
  place-items: center;
  padding: 20px;
  background: rgba(18, 38, 58, 0.45);
}
.adm-modal {
  width: 100%;
  max-width: 420px;
  padding: 22px;
}
.adm-modal h3 {
  font-size: 16px;
  margin-bottom: 8px;
}
.adm-modal p {
  font-size: 12px;
  line-height: 1.7;
}
.adm-temp-pw {
  margin: 16px 0;
  padding: 14px;
  text-align: center;
  font-family: Consolas, Monaco, monospace;
  font-size: 20px;
  letter-spacing: 0.12em;
  color: var(--teal-dark);
  background: var(--teal-soft);
  border-radius: 10px;
}
.adm-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
@media (max-width: 1180px) {
  .adm-grid {
    grid-template-columns: 1fr 1fr;
  }
  .adm-cols {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 720px) {
  .adm-grid {
    grid-template-columns: 1fr;
  }
  .adm-input {
    width: 100%;
  }
}
.adm-check-col {
  width: 40px;
  text-align: center;
}
.adm-check-col input {
  width: 15px;
  height: 15px;
  accent-color: var(--teal);
  cursor: pointer;
}
</style>
