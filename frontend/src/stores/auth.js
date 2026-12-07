/**
 * 文件：stores/auth.js
 * 职责：认证状态管理（Pinia store），维护登录 token 与当前用户信息。
 * 关键内容：
 *  - token 存于 localStorage（键 lb_token，由 api/client 管理）；用户信息缓存于 lb_user。
 *  - 提供 login / register / fetchMe / updateProfile / logout 等认证相关 action。
 */
import { defineStore } from 'pinia'
import { get, post, patch, getToken, setToken } from '../api/client'

const USER_KEY = 'lb_user'

// 从 localStorage 读取缓存的用户信息，解析失败时返回 null
function loadUser() {
  try {
    return JSON.parse(localStorage.getItem(USER_KEY)) || null
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: getToken(),
    user: loadUser()
  }),
  getters: {
    isLoggedIn: (s) => !!s.token
  },
  actions: {
    // 登录成功后统一落盘：更新 state 并写入 localStorage
    _save(token, user) {
      this.token = token
      this.user = user
      setToken(token)
      localStorage.setItem(USER_KEY, JSON.stringify(user))
    },
    // ---- 登录：账号 + 密码换取 token 与用户信息 ----
    async login(account, password) {
      const data = await post('/auth/login', { account, password })
      this._save(data.token, data.user)
    },
    // ---- 注册：提交注册信息，成功后直接登录 ----
    async register(payload) {
      const data = await post('/auth/register', payload)
      this._save(data.token, data.user)
    },
    // ---- 拉取当前用户信息并刷新本地缓存 ----
    async fetchMe() {
      const data = await get('/auth/me')
      this.user = data.user
      localStorage.setItem(USER_KEY, JSON.stringify(data.user))
    },
    // ---- 更新个人资料并同步本地缓存 ----
    async updateProfile(payload) {
      const data = await patch('/auth/me', payload)
      this.user = data.user
      localStorage.setItem(USER_KEY, JSON.stringify(data.user))
    },
    // ---- 退出登录：通知后端后清空本地登录态 ----
    async logout() {
      try {
        await post('/auth/logout')
      } catch {
        // 即使后端不可用也清除本地登录态
      }
      this.token = null
      this.user = null
      setToken(null)
      localStorage.removeItem(USER_KEY)
    }
  }
})
