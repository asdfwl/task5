/**
 * 文件：router/index.js
 * 职责：定义全站路由表与全局导航守卫。
 * 关键内容：
 *  - 所有页面组件均按需懒加载（动态 import）。
 *  - 路由 meta.requiresAuth 标记需登录的页面，meta.role 限定可访问角色。
 *  - beforeEach 守卫：未登录访问受限页跳 /login；已登录访问登录/注册页跳工作台；
 *    本地缓存用户角色与 meta.role 不符时回学习首页（无缓存时交给后端 403 兜底）。
 */
import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '../api/client'

const LandingView = () => import('../views/LandingView.vue')
const AuthView = () => import('../views/AuthView.vue')
const AppShell = () => import('../views/AppShell.vue')
const DashboardView = () => import('../views/DashboardView.vue')
const CoursesView = () => import('../views/CoursesView.vue')
const CourseDetailView = () => import('../views/CourseDetailView.vue')
const VocabView = () => import('../views/VocabView.vue')
const VocabBookView = () => import('../views/VocabBookView.vue')
const VocabSessionView = () => import('../views/VocabSessionView.vue')
const SpeakingView = () => import('../views/SpeakingView.vue')
const ExamsView = () => import('../views/ExamsView.vue')
const ReportView = () => import('../views/ReportView.vue')
const CommunityView = () => import('../views/CommunityView.vue')
const AdminView = () => import('../views/AdminView.vue')
const TeacherView = () => import('../views/TeacherView.vue')
const AssessmentView = () => import('../views/AssessmentView.vue')
const ProfileView = () => import('../views/ProfileView.vue')

const router = createRouter({
  history: createWebHistory(),
  routes: [
    // 落地页（营销首页）
    { path: '/', name: 'landing', component: LandingView },
    // 登录页
    { path: '/login', name: 'login', component: AuthView, props: { mode: 'login' } },
    // 注册页
    { path: '/register', name: 'register', component: AuthView, props: { mode: 'register' } },
    // 找回密码页
    { path: '/forgot-password', name: 'forgot-password', component: AuthView, props: { mode: 'forgot' } },
    // 水平测评页（按测评类型区分）
    { path: '/assessment/:type', name: 'assessment', component: AssessmentView },
    {
      // 登录后的应用外壳（侧边栏 + 顶栏布局），meta.requiresAuth：需登录
      path: '/app',
      component: AppShell,
      meta: { requiresAuth: true },
      redirect: '/app/dashboard',
      children: [
        // 学习工作台（首页仪表盘）
        { path: 'dashboard', name: 'dashboard', component: DashboardView },
        // 课程列表页
        { path: 'courses', name: 'courses', component: CoursesView },
        // 课程详情页
        { path: 'course/:slug', name: 'course-detail', component: CourseDetailView },
        // 词汇主页
        { path: 'vocab', name: 'vocab', component: VocabView },
        // 词书详情页
        { path: 'vocab/books/:bookId', name: 'vocab-book', component: VocabBookView },
        // 背单词学习会话页
        { path: 'vocab/session', name: 'vocab-session', component: VocabSessionView },
        // 口语练习页
        { path: 'speaking', name: 'speaking', component: SpeakingView },
        // 真题练习页
        { path: 'exams', name: 'exams', component: ExamsView },
        // 学习报告页
        { path: 'report', name: 'report', component: ReportView },
        // 个人资料页
        { path: 'profile', name: 'profile', component: ProfileView },
        // 社区讨论页
        { path: 'community', name: 'community', component: CommunityView },
        // 教师工作台，meta.role：仅教师/管理员可见
        { path: 'teacher', name: 'teacher', component: TeacherView, meta: { role: ['teacher', 'admin'] } },
        // 管理后台，meta.role：仅管理员/学生可见
        { path: 'admin', name: 'admin', component: AdminView, meta: { role: ['admin', 'student'] } }
      ]
    },
    // 兜底：未匹配路径一律回到落地页
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ],
  scrollBehavior: () => ({ top: 0 })
})

// ---- 全局导航守卫：登录态与角色校验 ----
router.beforeEach((to) => {
  const loggedIn = !!getToken()
  if (to.meta.requiresAuth && !loggedIn) {
    return { path: '/login' }
  }
  if (loggedIn && (to.path === '/login' || to.path === '/register' || to.path === '/forgot-password')) {
    return { path: '/app/dashboard' }
  }
  if (to.meta.role) {
    let user = null
    try {
      user = JSON.parse(localStorage.getItem('lb_user') || 'null')
    } catch {
      user = null
    }
    // 已有用户信息且角色不符时回到学习首页；无缓存时交给后端 403 兜底
    const roles = Array.isArray(to.meta.role) ? to.meta.role : [to.meta.role]
    if (user && !roles.includes(user.role)) {
      return { path: '/app/dashboard' }
    }
  }
  return true
})

export default router
