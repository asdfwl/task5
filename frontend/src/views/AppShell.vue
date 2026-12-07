<!--
  文件：AppShell.vue
  职责：登录后应用的整体布局壳（侧边栏导航 + 顶栏 + 全局搜索 + 用户菜单），内嵌 <router-view> 渲染各子页面
  路由：/app/*（所有登录后页面的父级布局）
  关键区块：侧边栏导航、移动端抽屉、顶栏全局搜索、用户下拉菜单、路由出口
-->
<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { get } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const auth = useAuthStore()
const router = useRouter()
const menuOpen = ref(false)
const navOpen = ref(false)

const canTeach = computed(() => ['teacher', 'admin'].includes(auth.user?.role))

// ---- 侧边栏导航配置 ----
const NAV = [
  { to: '/app/dashboard', icon: 'home', label: '学习首页', match: 'dashboard' },
  { to: '/app/courses', icon: 'book', label: '课程中心', match: 'courses' },
  { to: '/app/vocab', icon: 'layers', label: '背单词', match: 'vocab' },
  { to: '/app/exams', icon: 'target', label: '真题练习', match: 'exams' },
  { to: '/app/speaking', icon: 'mic', label: '口语跟读', match: 'speaking' },
  { to: '/app/report', icon: 'chart', label: '学习报告', match: 'report' }
]

onMounted(async () => {
  if (auth.token && !auth.user) {
    try { await auth.fetchMe() } catch { /* token 失效时 client 会跳转登录页 */ }
  }
})

// ---------- 全局搜索 ----------
const keyword = ref('')
const results = ref({ courses: [], words: [] })
const searching = ref(false)
const searchOpen = ref(false)
let timer = null

function onSearchInput() {
  clearTimeout(timer)
  const q = keyword.value.trim()
  if (!q) { results.value = { courses: [], words: [] }; searchOpen.value = false; return }
  timer = setTimeout(doSearch, 280)
}

async function doSearch() {
  const q = keyword.value.trim()
  if (!q) return
  searching.value = true
  searchOpen.value = true
  try {
    results.value = await get(`/dashboard/search?q=${encodeURIComponent(q)}`)
  } catch {
    results.value = { courses: [], words: [] }
  } finally {
    searching.value = false
  }
}

function clearSearch() {
  keyword.value = ''
  results.value = { courses: [], words: [] }
  searchOpen.value = false
}

function goCourse(slug) {
  clearSearch()
  navOpen.value = false
  router.push(`/app/course/${slug}`)
}

function goVocab(word) {
  clearSearch()
  navOpen.value = false
  router.push(`/app/vocab/book/${word.bookId}`)
}

function onSearchBlur() {
  // 延迟收起，让点击结果先触发
  setTimeout(() => { searchOpen.value = false }, 180)
}

const hasResult = computed(() => results.value.courses.length > 0 || results.value.words.length > 0)
const noResult = computed(() => searchOpen.value && !searching.value && keyword.value.trim() && !hasResult.value)

// ---------- 移动端抽屉 ----------
function closeNav() { navOpen.value = false }
function onKeydown(e) { if (e.key === 'Escape') { navOpen.value = false; menuOpen.value = false; searchOpen.value = false } }
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))

// ---- 用户信息展示与退出登录 ----
function initial(name) {
  return (name || '学').charAt(0)
}

function roleText(user) {
  if (!user) return ''
  if (user.role === 'admin') return '管理员'
  if (user.role === 'teacher') return '教师'
  const parts = []
  if (user.level) parts.push(user.level)
  if (user.target) parts.push(`目标 ${user.target}`)
  return parts.join(' · ') || (user.role === 'teacher' ? '教师' : '学习者')
}

async function logout() {
  await auth.logout()
  router.push('/login')
}
</script>

<template>
  <div class="appshell">
    <!-- 移动端遮罩 -->
    <div v-if="navOpen" class="nav-overlay" @click="closeNav"></div>

    <!-- ===== 侧边栏导航 ===== -->
    <aside class="sidebar" :class="{ open: navOpen }">
      <router-link class="brand brand-side" to="/" @click="closeNav">
        <span class="brand-mark"><svg viewBox="0 0 24 24" fill="none"><path d="M4 17V8a8 8 0 0 1 16 0v9" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/><path d="M4 17h16" stroke="#EE6A4B" stroke-width="2" stroke-linecap="round"/><path d="M9 17v-5a3 3 0 0 1 6 0v5" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/></svg></span>
        <span><span class="brand-name">LinguaBridge</span><div class="brand-sub">语桥 · ENGLISH</div></span>
      </router-link>
      <div class="side-label">学习</div>
      <nav class="side-nav">
        <router-link
          v-for="n in NAV" :key="n.to" class="nav-item" :to="n.to"
          :class="{ active: $route.path.startsWith(`/app/${n.match}`) }"
          @click="closeNav"
        >
          <Icon :name="n.icon" /> {{ n.label }}
        </router-link>
      </nav>
      <div class="side-label">社区</div>
      <nav class="side-nav">
        <router-link class="nav-item" to="/app/community" :class="{ active: $route.path.startsWith('/app/community') }" @click="closeNav">
          <Icon name="users" /> 学习小组
        </router-link>
      </nav>
      <template v-if="canTeach">
        <div class="side-label">教学</div>
        <nav class="side-nav">
          <router-link class="nav-item" to="/app/teacher" :class="{ active: $route.path.startsWith('/app/teacher') }" @click="closeNav">
            <Icon name="users" /> 教师工作台
          </router-link>
        </nav>
      </template>
      <template v-if="auth.user?.role === 'admin'">
        <div class="side-label">管理</div>
        <nav class="side-nav">
          <router-link class="nav-item" to="/app/admin" :class="{ active: $route.path.startsWith('/app/admin') }" @click="closeNav">
            <Icon name="shield" /> 后台管理
          </router-link>
        </nav>
      </template>
      <template v-else-if="auth.user?.role === 'student'">
        <div class="side-label">词库</div>
        <nav class="side-nav">
          <router-link class="nav-item" to="/app/admin" :class="{ active: $route.path.startsWith('/app/admin') }" @click="closeNav">
            <Icon name="layers" /> 词书管理
          </router-link>
        </nav>
      </template>
      <!-- ===== 侧边栏底部用户信息 ===== -->
      <div class="side-bottom">
        <div class="side-user">
          <span class="avatar">{{ initial(auth.user?.name) }}</span>
          <div>
            <div class="u-name">{{ auth.user?.name || '学习者' }}</div>
            <div class="u-role">{{ roleText(auth.user) }}</div>
          </div>
          <button class="side-logout" title="退出登录" aria-label="退出登录" @click="logout"><Icon name="logout" /></button>
        </div>
      </div>
    </aside>

    <!-- ===== 主区域（顶栏 + 路由出口） ===== -->
    <div class="main">
      <header class="topbar">
        <!-- 移动端汉堡 -->
        <button class="nav-toggle" aria-label="打开导航" @click="navOpen = true">
          <Icon name="list" />
        </button>

        <!-- 全局搜索 -->
        <div class="top-search">
          <Icon name="search" size="sm" class="ts-icon" />
          <input
            v-model="keyword"
            type="search"
            placeholder="搜索课程、单词…"
            aria-label="全局搜索"
            @input="onSearchInput"
            @keyup.enter="doSearch"
            @focus="keyword.trim() && (searchOpen = true)"
            @blur="onSearchBlur"
          />
          <button v-if="keyword" class="ts-clear" aria-label="清空" @click="clearSearch">✕</button>

          <div v-if="searchOpen && (hasResult || noResult || searching)" class="search-panel">
            <div v-if="searching" class="sp-empty">搜索中…</div>
            <template v-else-if="hasResult">
              <div v-if="results.courses.length" class="sp-group">
                <div class="sp-label">课程</div>
                <button v-for="c in results.courses" :key="c.slug" class="sp-item" @mousedown.prevent="goCourse(c.slug)">
                  <Icon name="book" size="sm" />
                  <span class="sp-main"><b>{{ c.title }}</b><small>{{ c.badge }}</small></span>
                  <Icon name="arrow" size="sm" class="sp-arrow" />
                </button>
              </div>
              <div v-if="results.words.length" class="sp-group">
                <div class="sp-label">单词</div>
                <button v-for="w in results.words" :key="w.id" class="sp-item" @mousedown.prevent="goVocab(w)">
                  <Icon name="layers" size="sm" />
                  <span class="sp-main"><b>{{ w.word }} <i class="sp-pos">{{ w.pos }}</i></b><small>{{ w.meaning }}</small></span>
                  <Icon name="arrow" size="sm" class="sp-pos" />
                </button>
              </div>
            </template>
            <div v-else-if="noResult" class="sp-empty">没有找到与「{{ keyword }}」相关的内容</div>
          </div>
        </div>

        <!-- ===== 顶栏右侧：用户菜单 ===== -->
        <div class="top-right">
          <div class="streak-chip"><Icon name="spark" size="sm" /> 语桥在线学习</div>
          <div class="user-menu-wrap">
            <button class="top-user" @click="menuOpen = !menuOpen">
              <span class="avatar">{{ initial(auth.user?.name) }}</span>
              <div>
                <div class="name">{{ auth.user?.name || '学习者' }}</div>
                <div class="role">{{ roleText(auth.user) }}</div>
              </div>
              <Icon name="down" size="sm" style="color:var(--muted-2)" />
            </button>
            <div v-if="menuOpen" class="user-menu" @mouseleave="menuOpen = false">
              <div class="um-head">
                <div class="um-name">{{ auth.user?.name }}</div>
                <div class="um-role">{{ auth.user?.account }}</div>
              </div>
              <router-link class="um-item" to="/app/profile" @click="menuOpen = false"><Icon name="user" size="sm" /> 个人信息</router-link>
              <router-link v-if="canTeach" class="um-item" to="/app/teacher" @click="menuOpen = false"><Icon name="users" size="sm" /> 教师工作台</router-link>
              <router-link v-if="auth.user?.role === 'admin'" class="um-item" to="/app/admin" @click="menuOpen = false"><Icon name="shield" size="sm" /> 后台管理</router-link>
              <router-link v-else-if="auth.user?.role === 'student'" class="um-item" to="/app/admin" @click="menuOpen = false"><Icon name="layers" size="sm" /> 词书管理</router-link>
              <button class="um-item danger" @click="logout"><Icon name="logout" size="sm" /> 退出登录</button>
            </div>
          </div>
        </div>
      </header>
      <router-view />
    </div>
  </div>
</template>
