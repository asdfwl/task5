<!--
  文件：components/RingProgress.vue
  职责：环形进度组件，用于展示完成百分比（如学习进度、打卡率）。
  Props：
    percent — 进度百分比 0~100（超出 100 会被截断）；
    size    — 圆环整体边长（px，默认 120）；
    text    — 圆心主文案（如 "68%"）；
    sub     — 圆心副文案（可选，如 "本周"）。
  关键区块：通过 SVG stroke-dasharray / stroke-dashoffset 实现圆弧进度，
  并整体旋转 -90° 使进度从正上方开始。无插槽、无事件。
-->
<script setup>
import { computed } from 'vue'
const props = defineProps({
  percent: { type: Number, default: 0 },
  size: { type: Number, default: 120 },
  text: { type: String, default: '' },
  sub: { type: String, default: '' }
})
const r = computed(() => (props.size - 14) / 2)
const circ = computed(() => 2 * Math.PI * r.value)
const offset = computed(() => circ.value * (1 - Math.min(100, props.percent) / 100))
</script>

<template>
  <div class="ring" :style="{ width: size + 'px', height: size + 'px' }">
    <svg :width="size" :height="size">
      <circle :cx="size/2" :cy="size/2" :r="r" fill="none" stroke="#E8E2D6" stroke-width="8" />
      <circle :cx="size/2" :cy="size/2" :r="r" fill="none" stroke="#EE6A4B" stroke-width="8"
        stroke-linecap="round" :stroke-dasharray="circ" :stroke-dashoffset="offset"
        :transform="`rotate(-90 ${size/2} ${size/2})`" />
    </svg>
    <div class="ring-text">
      <div class="ring-main">{{ text }}</div>
      <div v-if="sub" class="ring-sub">{{ sub }}</div>
    </div>
  </div>
</template>

<style scoped>
.ring{position:relative;display:grid;place-items:center}
.ring-text{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ring-main{font-size:22px;font-weight:800;color:var(--ink)}
.ring-sub{font-size:10px;color:var(--muted);margin-top:2px}
</style>
