/**
 * 文件：api/client.js
 * 职责：封装后端 REST API 请求（基于 fetch），统一管理 baseURL 与认证 token。
 * 关键内容：
 *  - getToken / setToken：token 在 localStorage（键 lb_token）的读写。
 *  - request：统一请求入口，自动注入 Authorization 头；401 时区分登录态失效
 *    （清登录态并跳 /login）与游客未登录（仅抛错）；非 2xx 抛出带 detail 的错误。
 *  - 导出 get / post / put / patch / del 五个便捷方法。
 */
// 后端地址：本地开发走 Vite 代理（相对路径）；线上由 VITE_API_BASE 指定后端域名
const API_ORIGIN = (import.meta.env.VITE_API_BASE || '').replace(/\/$/, '')
const BASE_URL = `${API_ORIGIN}/api`
const TOKEN_KEY = 'lb_token'

// 读取本地保存的登录 token
export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

// 写入或清除本地 token（传 null/空值表示清除）
export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

// ---- 统一请求入口：token 注入、401 处理、错误归一化 ----
async function request(method, path, body) {
  const headers = {}
  // 有 token 时注入 Authorization 请求头（Django REST Framework Token 认证格式）
  const token = getToken()
  if (token) headers.Authorization = `Token ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined
  })

  if (res.status === 401) {
    // 仅当本次请求携带了 token（即登录态失效）时才强制跳登录页；
    // 未登录游客访问受限接口只抛错，由调用方兜底（如落地页静态课程卡）
    if (token) {
      setToken(null)
      localStorage.removeItem('lb_user')
      if (location.pathname !== '/login') {
        location.href = '/login'
      }
      throw new Error('登录已失效，请重新登录')
    }
    throw new Error('未登录')
  }

  if (res.status === 204) return null

  // 尝试解析 JSON 响应体；无 JSON 体时按 null 处理
  let data = null
  try {
    data = await res.json()
  } catch {
    data = null
  }

  // 非 2xx：优先取后端返回的 detail 作为错误信息
  if (!res.ok) {
    throw new Error((data && data.detail) || `请求失败（${res.status}）`)
  }
  return data
}

// ---- 各 HTTP 方法的便捷封装 ----
export function get(path) {
  return request('GET', path)
}

export function post(path, body) {
  return request('POST', path, body)
}

export function put(path, body) {
  return request('PUT', path, body)
}

export function patch(path, body) {
  return request('PATCH', path, body)
}

export function del(path) {
  return request('DELETE', path)
}
