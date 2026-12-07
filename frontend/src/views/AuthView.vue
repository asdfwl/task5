<!--
  文件：AuthView.vue
  职责：认证页，同一组件承载登录 / 注册（QQ 邮箱验证码）/ 忘记密码重置三种模式，按路由 props.mode 切换
  路由：/login、/register、/forgot-password
  关键区块：左侧品牌视觉栏、登录表单、注册表单（验证码/密码强度）、忘记密码表单
-->
<script setup>
import { computed, onUnmounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { post } from '../api/client'
import Icon from '../components/Icon.vue'

const props = defineProps({
  mode: { type: String, default: 'login' } // login | register | forgot
})

const router = useRouter()
const auth = useAuthStore()

const mode = ref(['login', 'register', 'forgot'].includes(props.mode) ? props.mode : 'login')
const loading = ref(false)
const alert = ref({ type: '', text: '' })

// ---- 登录表单（含「记住密码」本地回填） ----
const loginForm = reactive({ account: '', password: '', showPw: false, remember: false })

const REMEMBER_KEY = 'lb_remember'
try {
  const saved = JSON.parse(localStorage.getItem(REMEMBER_KEY) || 'null')
  if (saved && saved.account) {
    loginForm.account = saved.account
    loginForm.password = saved.password || ''
    loginForm.remember = true
  }
} catch {
  localStorage.removeItem(REMEMBER_KEY)
}

// ---- 忘记密码表单 ----
const forgotForm = reactive({
  email: '',
  code: '',
  password: '',
  password2: '',
  showPw: false,
  showPw2: false
})

// ---- 注册表单与字段错误 ----
const regForm = reactive({
  name: '',
  email: '',
  code: '',
  level: '',
  target: '',
  password: '',
  password2: '',
  agree: false,
  showPw: false,
  showPw2: false
})
const errors = reactive({})

// ---- 下拉选项（等级 / 目标）与密码强度 ----
const levelOptions = [
  { value: 'A1', label: '零基础 · A1' },
  { value: 'A2', label: '入门 · A2' },
  { value: 'B1', label: '中级 · B1' },
  { value: 'B2', label: '中高级 · B2' },
  { value: 'C1', label: '高级 · C1' }
]
const targetOptions = [
  { value: 'IELTS', label: '雅思 IELTS' },
  { value: 'TOEFL', label: '托福 TOEFL' },
  { value: 'CET-4', label: '四级 CET-4' },
  { value: 'CET-6', label: '六级 CET-6' },
  { value: '考研英语', label: '考研英语' },
  { value: 'BEC', label: '商务英语 BEC' },
  { value: '日常口语', label: '日常口语' },
  { value: '职场英语', label: '职场英语' }
]

const isLogin = computed(() => mode.value === 'login')
const isRegister = computed(() => mode.value === 'register')
const isForgot = computed(() => mode.value === 'forgot')

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/
const QQ_EMAIL_RE = /^[^\s@]+@qq\.com$/i

const strength = computed(() => {
  const p = regForm.password
  if (!p) return { score: 0, label: '' }
  let score = 0
  if (p.length >= 8) score += 1
  if (/[A-Za-z]/.test(p) && /\d/.test(p)) score += 1
  if (/[^A-Za-z0-9]/.test(p) || p.length >= 12) score += 1
  return { score, label: ['较弱', '中等', '强'][Math.max(score - 1, 0)] || '较弱' }
})

// ---- 验证码倒计时 ----
const countdown = ref(0)
let timer = null

function startCountdown(seconds) {
  countdown.value = seconds
  clearInterval(timer)
  timer = setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0) {
      clearInterval(timer)
      timer = null
    }
  }, 1000)
}

onUnmounted(() => clearInterval(timer))

function resetCountdown() {
  clearInterval(timer)
  timer = null
  countdown.value = 0
}

function switchMode(m) {
  mode.value = m
  alert.value = { type: '', text: '' }
  resetCountdown()
  Object.keys(errors).forEach((k) => delete errors[k])
}

function showError(text) {
  alert.value = { type: 'err', text }
}

function clearFieldError(key) {
  delete errors[key]
}

// ---- 发送验证码（注册 / 重置密码） ----
async function sendCode() {
  if (countdown.value > 0 || loadingCode.value) return
  if (!EMAIL_RE.test(regForm.email.trim())) {
    errors.email = '请输入有效的邮箱地址'
    return
  }
  if (!QQ_EMAIL_RE.test(regForm.email.trim())) {
    errors.email = '注册需使用 QQ 邮箱（@qq.com）'
    return
  }
  clearFieldError('email')
  loadingCode.value = true
  alert.value = { type: '', text: '' }
  try {
    const data = await post('/auth/email-code', { email: regForm.email.trim().toLowerCase() })
    startCountdown(60)
    alert.value = {
      type: 'ok',
      text: data.devCode
        ? `验证码已发送，10 分钟内有效（开发模式验证码：${data.devCode}）`
        : '验证码已发送，请查收邮箱，10 分钟内有效'
    }
  } catch (e) {
    showError(e.message)
  } finally {
    loadingCode.value = false
  }
}

const loadingCode = ref(false)

async function sendResetCode() {
  if (countdown.value > 0 || loadingCode.value) return
  const email = forgotForm.email.trim().toLowerCase()
  if (!EMAIL_RE.test(email)) {
    errors.email = '请输入有效的邮箱地址'
    return
  }
  clearFieldError('email')
  loadingCode.value = true
  alert.value = { type: '', text: '' }
  try {
    const data = await post('/auth/password-code', { email })
    startCountdown(60)
    alert.value = {
      type: 'ok',
      text: data.devCode
        ? `验证码已发送，10 分钟内有效（开发模式验证码：${data.devCode}）`
        : '验证码已发送，请查收邮箱，10 分钟内有效'
    }
  } catch (e) {
    showError(e.message)
  } finally {
    loadingCode.value = false
  }
}

// ---- 表单校验 ----
function validateForgot() {
  Object.keys(errors).forEach((k) => delete errors[k])
  if (!EMAIL_RE.test(forgotForm.email.trim())) errors.email = '请输入有效的邮箱地址'
  if (!/^\d{6}$/.test(forgotForm.code.trim())) errors.code = '请输入 6 位邮箱验证码'
  if (forgotForm.password.length < 8) errors.password = '密码至少 8 位'
  else if (!/[A-Za-z]/.test(forgotForm.password) || !/\d/.test(forgotForm.password)) {
    errors.password = '密码需同时包含字母和数字'
  }
  if (forgotForm.password !== forgotForm.password2) errors.password2 = '两次输入的密码不一致'
  return Object.keys(errors).length === 0
}

function validateRegister() {
  Object.keys(errors).forEach((k) => delete errors[k])
  if (!regForm.name.trim()) errors.name = '请输入姓名 / 昵称'
  if (!EMAIL_RE.test(regForm.email.trim())) errors.email = '请输入有效的邮箱地址'
  else if (!QQ_EMAIL_RE.test(regForm.email.trim())) errors.email = '注册需使用 QQ 邮箱（@qq.com）'
  if (!/^\d{6}$/.test(regForm.code.trim())) errors.code = '请输入 6 位邮箱验证码'
  if (!regForm.level) errors.level = '请选择当前英语水平'
  if (!regForm.target) errors.target = '请选择学习目标'
  if (regForm.password.length < 8) errors.password = '密码至少 8 位'
  else if (!/[A-Za-z]/.test(regForm.password) || !/\d/.test(regForm.password)) {
    errors.password = '密码需同时包含字母和数字'
  }
  if (regForm.password !== regForm.password2) errors.password2 = '两次输入的密码不一致'
  if (!regForm.agree) errors.agree = '请先阅读并同意用户协议与隐私政策'
  return Object.keys(errors).length === 0
}

// ---- 提交：注册 / 重置密码 / 登录 ----
async function submitRegister() {
  if (loading.value) return
  alert.value = { type: '', text: '' }
  if (!validateRegister()) return
  loading.value = true
  try {
    await auth.register({
      name: regForm.name.trim(),
      email: regForm.email.trim().toLowerCase(),
      code: regForm.code.trim(),
      password: regForm.password,
      level: regForm.level,
      target: regForm.target
    })
    router.push('/app/dashboard')
  } catch (e) {
    showError(e.message)
  } finally {
    loading.value = false
  }
}

async function submitForgot() {
  if (loading.value) return
  alert.value = { type: '', text: '' }
  if (!validateForgot()) return
  loading.value = true
  try {
    const email = forgotForm.email.trim().toLowerCase()
    await post('/auth/password-reset', {
      email,
      code: forgotForm.code.trim(),
      password: forgotForm.password
    })
    loginForm.account = email
    loginForm.password = ''
    forgotForm.code = ''
    forgotForm.password = ''
    forgotForm.password2 = ''
    switchMode('login')
    alert.value = { type: 'ok', text: '密码已重置，请使用新密码登录' }
  } catch (e) {
    showError(e.message)
  } finally {
    loading.value = false
  }
}

async function submitLogin() {
  if (loading.value) return
  const { account, password } = loginForm
  if (!account.trim()) return showError('请输入邮箱 / 账号')
  if (!password) return showError('请输入密码')
  loading.value = true
  alert.value = { type: '', text: '' }
  try {
    await auth.login(account.trim(), password)
    if (loginForm.remember) {
      localStorage.setItem(REMEMBER_KEY, JSON.stringify({ account: account.trim(), password }))
    } else {
      localStorage.removeItem(REMEMBER_KEY)
    }
    const role = auth.user?.role
    router.push(role === 'admin' ? '/app/admin' : role === 'teacher' ? '/app/teacher' : '/app/dashboard')
  } catch (e) {
    showError(e.message)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth">
    <!-- ===== 左侧品牌视觉栏 ===== -->
    <aside class="auth-visual">
      <router-link class="brand" to="/">
        <span class="brand-mark"><svg viewBox="0 0 24 24" fill="none"><path d="M4 17V8a8 8 0 0 1 16 0v9" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/><path d="M4 17h16" stroke="#EE6A4B" stroke-width="2" stroke-linecap="round"/><path d="M9 17v-5a3 3 0 0 1 6 0v5" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/></svg></span>
        <span><span class="brand-name">LinguaBridge</span><div class="brand-sub">语桥 · ENGLISH</div></span>
      </router-link>
      <div class="auth-visual-body">
        <div class="auth-kicker">MAKE ENGLISH A DAILY HABIT</div>
        <h1>把英语，<b>学进生活里。</b></h1>
        <p class="auth-visual-sub">不必等一个完整的下午。每天 20 分钟，用真实场景练听力、开口说、记得住。</p>
        <div class="auth-points">
          <div class="auth-point"><span class="tick"><Icon name="check" size="sm" /></span> 分级测评 + 动态学习路径，知道下一步练什么</div>
          <div class="auth-point"><span class="tick"><Icon name="check" size="sm" /></span> AI 口语评分与逐音纠错，开口就有反馈</div>
          <div class="auth-point"><span class="tick"><Icon name="check" size="sm" /></span> 遗忘曲线驱动的复习队列，把学过的留住</div>
        </div>
      </div>
      <div class="auth-visual-foot"><Icon name="shield" size="sm" /> LINGUABRIDGE · 在线英语学习系统 v1.0</div>
    </aside>

    <!-- ===== 右侧表单区（登录/注册/忘记密码三模式） ===== -->
    <div class="auth-form-pane">
      <div class="auth-top">
        <router-link to="/"><Icon name="arrow-left" size="sm" /> 返回首页</router-link>
        <span v-if="!isLogin">已经有账号？
          <a class="top-link" @click="switchMode('login')">直接登录</a>
        </span>
      </div>

      <!-- ===== 登录表单 ===== -->
      <!-- 登录 -->
      <div v-if="isLogin" class="form-card">
        <span class="auth-role-badge">STUDENT / TEACHER</span>
        <h2>欢迎回来</h2>
        <p class="form-sub">登录后继续你的学习路径。课程进度、词汇复习和口语记录都会保存在当前账号下。</p>
        <div v-if="alert.text" class="form-alert" :class="{ ok: alert.type === 'ok' }" role="alert">{{ alert.text }}</div>
        <form novalidate @submit.prevent="submitLogin">
          <div class="field">
            <label class="field-label">邮箱 / 账号<span class="req">*</span></label>
            <div class="control">
              <Icon name="mail" size="sm" />
              <input v-model="loginForm.account" type="text" autocomplete="username" placeholder="请输入注册邮箱或账号">
            </div>
          </div>
          <div class="field">
            <label class="field-label">密码<span class="req">*</span></label>
            <div class="control">
              <Icon name="lock" size="sm" />
              <input v-model="loginForm.password" :type="loginForm.showPw ? 'text' : 'password'" autocomplete="current-password" placeholder="请输入登录密码">
              <button type="button" class="pw-toggle" :aria-label="loginForm.showPw ? '隐藏密码' : '显示密码'" @click="loginForm.showPw = !loginForm.showPw">
                <Icon :name="loginForm.showPw ? 'eye-off' : 'eye'" size="sm" />
              </button>
            </div>
            <div class="pw-foot">
              <label class="remember">
                <input v-model="loginForm.remember" type="checkbox">
                <span>记住密码</span>
              </label>
              <a class="forgot-link" href="/forgot-password">忘记密码？</a>
            </div>
          </div>
          <button class="submit" type="submit" :disabled="loading">{{ loading ? '登录中…' : '登录' }}</button>
        </form>
        <div class="auth-switch">还没有账号？<a @click="switchMode('register')">免费注册</a></div>
      </div>

      <!-- ===== 注册表单（邮箱验证码 + 密码强度） ===== -->
      <!-- 注册 -->
      <div v-else-if="isRegister" class="form-card">
        <span class="auth-role-badge">CREATE ACCOUNT</span>
        <h2>创建学习账号</h2>
        <p class="form-sub">完成邮箱验证，建立你的学习档案与专属学习路径。</p>
        <div v-if="alert.text" class="form-alert" :class="{ ok: alert.type === 'ok' }" role="alert">{{ alert.text }}</div>
        <form novalidate @submit.prevent="submitRegister">
          <div class="field">
            <label class="field-label">姓名 / 昵称<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.name }">
              <Icon name="user" size="sm" />
              <input v-model="regForm.name" type="text" maxlength="16" placeholder="怎么称呼你" @input="clearFieldError('name')">
            </div>
            <p v-if="errors.name" class="field-err">{{ errors.name }}</p>
          </div>

          <div class="field">
            <label class="field-label">邮箱<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.email }">
              <Icon name="mail" size="sm" />
              <input v-model="regForm.email" type="email" autocomplete="email" placeholder="yourname@qq.com，用于登录" @input="clearFieldError('email')">
            </div>
            <p v-if="errors.email" class="field-err">{{ errors.email }}</p>
            <p class="hint">注册仅支持 QQ 邮箱（@qq.com），验证码将发送到该邮箱。</p>
          </div>

          <div class="field">
            <label class="field-label">邮箱验证码<span class="req">*</span></label>
            <div class="control code-control" :class="{ invalid: errors.code }">
              <Icon name="shield" size="sm" />
              <input v-model="regForm.code" type="text" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="输入 6 位验证码" @input="clearFieldError('code')">
              <span class="code-divider"></span>
              <button type="button" class="code-btn" :disabled="countdown > 0 || loadingCode" @click="sendCode">
                {{ countdown > 0 ? `${countdown}s 后重发` : (loadingCode ? '发送中…' : '获取验证码') }}
              </button>
            </div>
            <p v-if="errors.code" class="field-err">{{ errors.code }}</p>
            <p class="hint">验证码将发送至上方邮箱，10 分钟内有效。</p>
          </div>

          <div class="field-grid">
            <div class="field">
              <label class="field-label">当前英语水平<span class="req">*</span></label>
              <div class="control select-control" :class="{ invalid: errors.level, empty: !regForm.level }">
                <select v-model="regForm.level" @change="clearFieldError('level')">
                  <option value="" disabled>请选择</option>
                  <option v-for="o in levelOptions" :key="o.value" :value="o.value">{{ o.label }}</option>
                </select>
                <Icon name="down" size="sm" class="select-arrow" />
              </div>
              <p v-if="errors.level" class="field-err">{{ errors.level }}</p>
            </div>
            <div class="field">
              <label class="field-label">学习目标<span class="req">*</span></label>
              <div class="control select-control" :class="{ invalid: errors.target, empty: !regForm.target }">
                <select v-model="regForm.target" @change="clearFieldError('target')">
                  <option value="" disabled>请选择</option>
                  <option v-for="o in targetOptions" :key="o.value" :value="o.value">{{ o.label }}</option>
                </select>
                <Icon name="down" size="sm" class="select-arrow" />
              </div>
              <p v-if="errors.target" class="field-err">{{ errors.target }}</p>
            </div>
          </div>

          <div class="field">
            <label class="field-label">设置密码<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.password }">
              <Icon name="lock" size="sm" />
              <input v-model="regForm.password" :type="regForm.showPw ? 'text' : 'password'" autocomplete="new-password" placeholder="至少 8 位，包含字母和数字" @input="clearFieldError('password')">
              <button type="button" class="pw-toggle" :aria-label="regForm.showPw ? '隐藏密码' : '显示密码'" @click="regForm.showPw = !regForm.showPw">
                <Icon :name="regForm.showPw ? 'eye-off' : 'eye'" size="sm" />
              </button>
            </div>
            <div v-if="regForm.password" class="strength">
              <span v-for="n in 3" :key="n" class="bar" :class="strength.score >= n ? `lv${strength.score}` : ''"></span>
              <span class="strength-label" :class="`lv${strength.score}`">{{ strength.label }}</span>
            </div>
            <p v-if="errors.password" class="field-err">{{ errors.password }}</p>
            <p class="hint">建议使用大小写字母、数字与符号的组合。</p>
          </div>

          <div class="field">
            <label class="field-label">确认密码<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.password2 }">
              <Icon name="lock" size="sm" />
              <input v-model="regForm.password2" :type="regForm.showPw2 ? 'text' : 'password'" autocomplete="new-password" placeholder="再次输入密码" @input="clearFieldError('password2')">
              <button type="button" class="pw-toggle" :aria-label="regForm.showPw2 ? '隐藏密码' : '显示密码'" @click="regForm.showPw2 = !regForm.showPw2">
                <Icon :name="regForm.showPw2 ? 'eye-off' : 'eye'" size="sm" />
              </button>
            </div>
            <p v-if="errors.password2" class="field-err">{{ errors.password2 }}</p>
          </div>

          <label class="agree" :class="{ invalid: errors.agree }">
            <span class="box" :class="{ checked: regForm.agree }">
              <svg v-if="regForm.agree" viewBox="0 0 24 24" fill="none"><path d="M20 6 9 17l-5-5" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </span>
            <input v-model="regForm.agree" type="checkbox" class="agree-input" @change="clearFieldError('agree')">
            <span class="agree-text">我已阅读并同意<a @click.stop>用户协议</a>与<a @click.stop>隐私政策</a></span>
          </label>
          <p v-if="errors.agree" class="field-err">{{ errors.agree }}</p>

          <button class="submit" type="submit" :disabled="loading">{{ loading ? '创建中…' : '创建账号' }}</button>
        </form>
        <div class="auth-switch">已经有账号？<a @click="switchMode('login')">直接登录</a></div>
      </div>

      <!-- ===== 忘记密码表单 ===== -->
      <!-- 忘记密码 -->
      <div v-else class="form-card">
        <span class="auth-role-badge">RESET PASSWORD</span>
        <h2>找回密码</h2>
        <p class="form-sub">输入注册邮箱，获取验证码后即可设置新密码，旧密码与登录状态将立即失效。</p>
        <div v-if="alert.text" class="form-alert" :class="{ ok: alert.type === 'ok' }" role="alert">{{ alert.text }}</div>
        <form novalidate @submit.prevent="submitForgot">
          <div class="field">
            <label class="field-label">注册邮箱<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.email }">
              <Icon name="mail" size="sm" />
              <input v-model="forgotForm.email" type="email" autocomplete="email" placeholder="请输入注册时使用的邮箱" @input="clearFieldError('email')">
            </div>
            <p v-if="errors.email" class="field-err">{{ errors.email }}</p>
          </div>

          <div class="field">
            <label class="field-label">邮箱验证码<span class="req">*</span></label>
            <div class="control code-control" :class="{ invalid: errors.code }">
              <Icon name="shield" size="sm" />
              <input v-model="forgotForm.code" type="text" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="输入 6 位验证码" @input="clearFieldError('code')">
              <span class="code-divider"></span>
              <button type="button" class="code-btn" :disabled="countdown > 0 || loadingCode" @click="sendResetCode">
                {{ countdown > 0 ? `${countdown}s 后重发` : (loadingCode ? '发送中…' : '获取验证码') }}
              </button>
            </div>
            <p v-if="errors.code" class="field-err">{{ errors.code }}</p>
            <p class="hint">验证码将发送至上方注册邮箱，10 分钟内有效且仅可使用一次。</p>
          </div>

          <div class="field">
            <label class="field-label">新密码<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.password }">
              <Icon name="lock" size="sm" />
              <input v-model="forgotForm.password" :type="forgotForm.showPw ? 'text' : 'password'" autocomplete="new-password" placeholder="至少 8 位，包含字母和数字" @input="clearFieldError('password')">
              <button type="button" class="pw-toggle" :aria-label="forgotForm.showPw ? '隐藏密码' : '显示密码'" @click="forgotForm.showPw = !forgotForm.showPw">
                <Icon :name="forgotForm.showPw ? 'eye-off' : 'eye'" size="sm" />
              </button>
            </div>
            <p v-if="errors.password" class="field-err">{{ errors.password }}</p>
          </div>

          <div class="field">
            <label class="field-label">确认新密码<span class="req">*</span></label>
            <div class="control" :class="{ invalid: errors.password2 }">
              <Icon name="lock" size="sm" />
              <input v-model="forgotForm.password2" :type="forgotForm.showPw2 ? 'text' : 'password'" autocomplete="new-password" placeholder="再次输入新密码" @input="clearFieldError('password2')">
              <button type="button" class="pw-toggle" :aria-label="forgotForm.showPw2 ? '隐藏密码' : '显示密码'" @click="forgotForm.showPw2 = !forgotForm.showPw2">
                <Icon :name="forgotForm.showPw2 ? 'eye-off' : 'eye'" size="sm" />
              </button>
            </div>
            <p v-if="errors.password2" class="field-err">{{ errors.password2 }}</p>
          </div>

          <button class="submit" type="submit" :disabled="loading">{{ loading ? '重置中…' : '重置密码' }}</button>
        </form>
        <div class="auth-switch">想起密码了？<a @click="switchMode('login')">直接登录</a></div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-form-pane {
  padding: 26px 44px 40px;
  background: var(--paper);
}
.form-card {
  width: 100%;
  max-width: 560px;
  margin: auto;
  padding: 26px 0 30px;
}
.form-card h2 {
  font-family: Georgia, "Microsoft YaHei UI", serif;
  font-size: 27px;
  letter-spacing: -0.02em;
  margin: 10px 0 6px;
}
.form-sub {
  font-size: 12px;
  color: var(--muted);
  line-height: 1.75;
  margin-bottom: 22px;
}
.top-link {
  color: var(--teal-dark);
  font-weight: 700;
  cursor: pointer;
  border-bottom: 1px solid var(--teal-soft);
}
.field {
  margin-bottom: 18px;
}
.field-label {
  display: block;
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 8px;
  letter-spacing: -0.01em;
}
.field-label .req {
  color: var(--coral);
  margin-left: 3px;
  font-weight: 700;
}
.pw-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 10px;
}
.remember {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12.5px;
  color: var(--muted);
  cursor: pointer;
  user-select: none;
}
.remember input {
  width: 15px;
  height: 15px;
  margin: 0;
  accent-color: var(--teal-dark);
  cursor: pointer;
}
.forgot-link {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--teal-dark);
  text-decoration: none;
  cursor: pointer;
}
.forgot-link:hover {
  text-decoration: underline;
}
.control {
  display: flex;
  align-items: center;
  gap: 11px;
  height: 54px;
  padding: 0 16px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 14px;
  transition: border-color 0.18s, box-shadow 0.18s;
}
.control:focus-within {
  border-color: var(--muted-2);
  box-shadow: 0 0 0 3px rgba(18, 38, 58, 0.06);
}
.control.invalid {
  border-color: var(--coral);
  background: var(--coral-soft);
}
.control :deep(.ic) {
  color: var(--muted-2);
  flex: 0 0 auto;
}
.control input {
  flex: 1;
  min-width: 0;
  width: 100%;
  font-size: 14px;
  color: var(--ink);
  background: none;
  border: none;
  outline: none;
}
.control input::placeholder {
  color: var(--muted-2);
}
.pw-toggle {
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  padding: 4px;
  color: var(--muted-2);
  background: none;
  border: none;
  cursor: pointer;
}
.pw-toggle:hover {
  color: var(--ink);
}
.code-control {
  padding-right: 0;
}
.code-divider {
  width: 1px;
  height: 22px;
  background: var(--line);
  flex: 0 0 auto;
}
.code-btn {
  flex: 0 0 auto;
  height: 100%;
  padding: 0 18px;
  color: var(--teal);
  font-size: 13px;
  font-weight: 700;
  background: none;
  border: none;
  cursor: pointer;
  white-space: nowrap;
}
.code-btn:hover:not(:disabled) {
  color: var(--teal-dark);
}
.code-btn:disabled {
  color: var(--muted-2);
  cursor: not-allowed;
}
.hint {
  font-size: 11.5px;
  color: var(--muted-2);
  margin-top: 7px;
  line-height: 1.6;
}
.field-err {
  font-size: 11.5px;
  color: var(--coral-dark);
  margin-top: 6px;
}
.field-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.select-control {
  position: relative;
  padding-right: 38px;
}
.select-control select {
  flex: 1;
  width: 100%;
  height: 100%;
  font-size: 13.5px;
  color: var(--ink);
  background: none;
  border: none;
  outline: none;
  appearance: none;
  cursor: pointer;
}
.select-control.empty select {
  color: var(--muted);
}
.select-arrow {
  position: absolute;
  right: 14px;
  pointer-events: none;
  color: var(--muted-2);
}
.strength {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 9px;
}
.strength .bar {
  flex: 1;
  height: 4px;
  border-radius: 2px;
  background: var(--line);
  transition: background 0.2s;
}
.strength .bar.lv1 {
  background: var(--coral);
}
.strength .bar.lv2 {
  background: var(--gold);
}
.strength .bar.lv3 {
  background: var(--teal);
}
.strength-label {
  flex: 0 0 auto;
  font-size: 11px;
  font-weight: 700;
  color: var(--muted);
}
.strength-label.lv1 {
  color: var(--coral-dark);
}
.strength-label.lv2 {
  color: #98701E;
}
.strength-label.lv3 {
  color: var(--teal-dark);
}
.agree {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin: 4px 0 22px;
  font-size: 12.5px;
  color: var(--muted);
  cursor: pointer;
  position: relative;
}
.agree.invalid .box {
  border-color: var(--coral);
}
.agree-input {
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
  pointer-events: none;
}
.agree .box {
  flex: 0 0 auto;
  width: 18px;
  height: 18px;
  margin-top: 1px;
  border: 1.5px solid var(--muted-2);
  border-radius: 4px;
  background: #fff;
  display: grid;
  place-items: center;
  transition: 0.16s;
}
.agree .box.checked {
  background: var(--ink);
  border-color: var(--ink);
}
.agree .box svg {
  width: 12px;
  height: 12px;
}
.agree-text a {
  color: var(--teal-dark);
  font-weight: 600;
  cursor: pointer;
}
.submit {
  width: 100%;
  height: 54px;
  border-radius: 14px;
  background: var(--ink);
  color: #fff;
  font-size: 14.5px;
  font-weight: 700;
  letter-spacing: 0.01em;
  border: none;
  cursor: pointer;
  box-shadow: 0 12px 28px rgba(18, 38, 58, 0.18);
  transition: background 0.2s, transform 0.2s;
}
.submit:hover {
  background: var(--ink-2);
  transform: translateY(-1px);
}
.submit:disabled {
  opacity: 0.55;
  cursor: not-allowed;
  transform: none;
}
.auth-switch a {
  cursor: pointer;
}
@media (max-width: 960px) {
  .auth-form-pane {
    padding: 22px 24px 32px;
  }
  .field-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
@media (max-width: 720px) {
  .auth {
    grid-template-columns: 1fr;
  }
  .auth-visual {
    display: none;
  }
}
</style>
