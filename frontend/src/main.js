/**
 * 文件：main.js
 * 职责：应用入口，创建 Vue 实例并挂载到 #app。
 * 关键内容：注册 Pinia（状态管理）与 Vue Router（路由），并引入全局样式 main.css。
 */
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import './styles/main.css'

createApp(App)
  .use(createPinia())
  .use(router)
  .mount('#app')
