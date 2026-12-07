<!--
  文件：components/PlanList.vue
  职责：今日学习计划列表（仪表盘），支持勾选完成与新增自定义计划。
  Props：
    items — 计划项数组，元素形如 { id, title, meta, done }（父组件传入，新增项会直接 push 进该数组）。
  事件：
    updated — 新增计划成功后触发，通知父组件刷新（如学习进度统计）。
  关键区块：
    toggle() — 点击条目调用后端切换完成状态并就地更新 item.done；
    add()    — 提交新计划，成功后追加到列表并 emit('updated')。
  无插槽。
-->
<script setup>
import { ref } from 'vue'
import { post } from '../api/client'
import Icon from './Icon.vue'

const props = defineProps({
  items: { type: Array, default: () => [] }
})
const emit = defineEmits(['updated'])

const newTitle = ref('')
const adding = ref(false)
const err = ref('')

async function toggle(item) {
  err.value = ''
  try {
    const t = await post(`/dashboard/plan/${item.id}/toggle`)
    item.done = t.done
  } catch (e) {
    err.value = e.message
  }
}

async function add() {
  const title = newTitle.value.trim()
  if (!title || adding.value) return
  adding.value = true
  err.value = ''
  try {
    const t = await post('/dashboard/plan', { title, meta: '自定义任务' })
    props.items.push(t)
    newTitle.value = ''
    emit('updated')
  } catch (e) {
    err.value = e.message
  } finally {
    adding.value = false
  }
}
</script>

<template>
  <div>
    <div v-if="err" class="form-alert">{{ err }}</div>
    <div v-if="!items.length && !err" class="muted" style="font-size:11.5px;padding:10px 0">今天还没有计划，添加一项开始吧。</div>
    <div
      v-for="item in items" :key="item.id"
      class="plan-item" :class="{ 'is-done': item.done }"
      @click="toggle(item)"
    >
      <span class="check" :class="{ done: item.done }"><Icon name="check" size="sm" /></span>
      <div class="plan-copy">
        <div class="t">{{ item.title }}</div>
        <div class="s">{{ item.meta }}</div>
      </div>
    </div>
    <div class="plan-add" @click.stop>
      <input v-model="newTitle" placeholder="添加一项今日计划…" maxlength="40" @keyup.enter="add">
      <button class="btn btn-ink" type="button" :disabled="adding || !newTitle.trim()" @click="add">添加</button>
    </div>
  </div>
</template>
