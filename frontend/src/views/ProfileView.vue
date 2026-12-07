<!--
  文件：ProfileView.vue
  职责：个人信息页，查看并编辑昵称、CEFR 等级和学习目标
  路由：/app/profile
  关键区块：页面头部、资料卡（展示模式）、编辑表单（等级选择/目标输入）
-->
<script setup>
import { computed, reactive, ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const auth = useAuthStore()

const editing = ref(false)
const saving = ref(false)
const error = ref('')
const success = ref(false)

const form = reactive({ name: '', level: 'A1', target: '' })

// ---- CEFR 等级选项 ----
const LEVELS = [
  { value: 'A1', label: 'A1 入门级' },
  { value: 'A2', label: 'A2 初级' },
  { value: 'B1', label: 'B1 中级' },
  { value: 'B2', label: 'B2 中高级' },
  { value: 'C1', label: 'C1 高级' },
  { value: 'C2', label: 'C2 精通级' }
]

const roleText = computed(() => ({ admin: '管理员', teacher: '教师', student: '学习者' }[auth.user?.role] || '学习者'))
const levelLabel = computed(() => LEVELS.find((l) => l.value === auth.user?.level)?.label || auth.user?.level || '未设置')

// ---- 编辑与保存 ----
function startEdit() {
  form.name = auth.user?.name || ''
  form.level = auth.user?.level || 'A1'
  form.target = auth.user?.target || ''
  error.value = ''
  success.value = false
  editing.value = true
}

function cancelEdit() {
  editing.value = false
  error.value = ''
}

async function save() {
  if (saving.value) return
  error.value = ''
  success.value = false
  if (!form.name.trim()) {
    error.value = '昵称不能为空'
    return
  }
  saving.value = true
  try {
    await auth.updateProfile({ name: form.name.trim(), level: form.level, target: form.target.trim() })
    editing.value = false
    success.value = true
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="view profile-view">
    <div class="page-head">
      <div>
        <div class="eyebrow">MY PROFILE</div>
        <h1>个人信息</h1>
        <div class="sub">管理你的昵称、当前水平和学习目标，让内容推荐更贴合你的节奏。</div>
      </div>
      <div class="head-actions">
        <button v-if="!editing" class="btn btn-coral" type="button" @click="startEdit">
          <Icon name="user" size="sm" /> 编辑资料
        </button>
      </div>
    </div>

    <div v-if="success" class="form-alert ok">个人信息已保存，推荐内容将按新的等级与目标调整。</div>

    <!-- ===== 资料卡：头像与角色 ===== -->
    <div class="pf-card">
      <div class="pf-hero">
        <span class="pf-avatar">{{ (auth.user?.name || '学').charAt(0) }}</span>
        <div class="pf-hero-info">
          <b>{{ auth.user?.name || '学习者' }}</b>
          <span>{{ auth.user?.account }}</span>
        </div>
        <span class="pf-role-chip">{{ roleText }}</span>
      </div>

      <!-- ===== 展示模式：资料字段 ===== -->
      <div v-if="!editing" class="pf-grid">
        <div class="pf-item">
          <label>昵称</label>
          <div class="pf-val">{{ auth.user?.name || '—' }}</div>
        </div>
        <div class="pf-item">
          <label>当前等级</label>
          <div class="pf-val">{{ levelLabel }}</div>
        </div>
        <div class="pf-item wide">
          <label>学习目标</label>
          <div class="pf-val">{{ auth.user?.target || '未设置' }}</div>
        </div>
      </div>

      <!-- ===== 编辑模式：表单 ===== -->
      <div v-else class="pf-form">
        <div v-if="error" class="form-alert">{{ error }}</div>
        <div class="pf-field">
          <label>昵称</label>
          <input v-model="form.name" type="text" maxlength="16" placeholder="给自己起个昵称" @keyup.enter="save">
        </div>
        <div class="pf-field">
          <label>当前等级</label>
          <div class="pf-levels">
            <button
              v-for="l in LEVELS" :key="l.value" type="button"
              class="pf-level-btn" :class="{ active: form.level === l.value }"
              @click="form.level = l.value"
            >{{ l.label }}</button>
          </div>
        </div>
        <div class="pf-field">
          <label>学习目标</label>
          <input v-model="form.target" type="text" maxlength="64" placeholder="例如：备考四级、雅思 6.5、零基础入门" @keyup.enter="save">
        </div>
        <div class="pf-actions">
          <button class="btn btn-soft" type="button" :disabled="saving" @click="cancelEdit">取消</button>
          <button class="btn btn-coral" type="button" :disabled="saving" @click="save">
            {{ saving ? '保存中…' : '保存修改' }}
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.pf-card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:26px 28px}
.pf-hero{display:flex;align-items:center;gap:16px;padding-bottom:20px;border-bottom:1px solid var(--line);margin-bottom:22px}
.pf-avatar{width:58px;height:58px;border-radius:50%;background:var(--coral);color:#fff;font-size:22px;display:flex;align-items:center;justify-content:center;flex:none}
.pf-hero-info{display:flex;flex-direction:column;gap:3px;flex:1;min-width:0}
.pf-hero-info b{font-size:17px;color:var(--ink)}
.pf-hero-info span{font-size:12px;color:var(--muted)}
.pf-role-chip{font-size:11px;padding:4px 12px;border-radius:999px;background:var(--teal-soft);color:var(--teal-dark);border:1px solid var(--teal-soft)}
.pf-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.pf-item.wide{grid-column:1/-1}
.pf-item label,.pf-field label{display:block;font-size:11px;color:var(--muted);margin-bottom:7px}
.pf-val{font-size:14px;color:var(--ink)}
.pf-form{max-width:520px}
.pf-field{margin-bottom:18px}
.pf-field input{width:100%;height:42px;padding:0 13px;font-size:13px;background:#fff;border:1px solid var(--line);border-radius:11px;outline:none;transition:.18s}
.pf-field input:focus{border-color:var(--muted-2);box-shadow:0 0 0 3px rgba(18,38,58,.05)}
.pf-levels{display:flex;flex-wrap:wrap;gap:8px}
.pf-level-btn{border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 14px;font-size:12px;color:var(--muted);cursor:pointer;transition:.15s}
.pf-level-btn:hover{border-color:var(--muted-2);color:var(--ink)}
.pf-level-btn.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.pf-actions{display:flex;justify-content:flex-end;gap:10px;margin-top:22px}
@media (max-width:640px){.pf-grid{grid-template-columns:1fr}.pf-card{padding:20px}}
</style>
