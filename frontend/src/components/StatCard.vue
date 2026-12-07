<!--
  文件：components/StatCard.vue
  职责：统计指标卡片，展示“图标 + 数值 + 单位 + 说明”的组合（用于仪表盘/报告等）。
  Props：
    icon  — 图标名（对应 Icon.vue 的 name）；
    tone  — 图标配色：teal（默认）/ coral / gold / ink；
    value — 主数值（字符串或数字）；
    unit  — 数值后的小号单位（可选，如 "天"、"词"）；
    label — 指标说明文字。
  无插槽、无事件。
-->
<script setup>
import Icon from './Icon.vue'

defineProps({
  icon: { type: String, required: true },
  tone: { type: String, default: 'teal' }, // teal | coral | gold | ink
  value: { type: [String, Number], required: true },
  unit: { type: String, default: '' },
  label: { type: String, required: true }
})
</script>

<template>
  <div class="stat-card">
    <span class="stat-ic" :class="tone"><Icon :name="icon" /></span>
    <div class="stat-copy">
      <div class="v">{{ value }} <small>{{ unit }}</small></div>
      <div class="k">{{ label }}</div>
    </div>
  </div>
</template>
