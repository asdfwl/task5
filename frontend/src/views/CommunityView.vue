<!--
  文件：CommunityView.vue
  职责：学习小组社区页，左侧小组列表、右侧小组帖子流，支持加入小组、发帖、点赞
  路由：/app/community
  关键区块：页面头部、小组列表侧栏、小组详情与发帖框、帖子流
-->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { get, post } from '../api/client'
import Icon from '../components/Icon.vue'

const groups = ref([])
const groupsLoading = ref(true)
const groupsError = ref('')
const selectedId = ref(null)

const posts = ref([])
const postsLoading = ref(false)
const postsError = ref('')

const pageError = ref('')
const draft = ref('')
const posting = ref(false)
const joining = ref(false)

let postSeq = 0

const selected = computed(() => groups.value.find((g) => g.id === selectedId.value) || null)

const draftCount = computed(() => draft.value.length)

// ---- 展示辅助：头像字母 / 色调 / 小组徽标 ----
function initial(name) {
  return (name || '学').charAt(0)
}

function toneClass(tone) {
  return `tone-${tone || 'teal'}`
}

function groupMark(g) {
  return (g.en || 'LB').replace(/[^A-Za-z0-9 ]/g, '').split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w.charAt(0)).join('').toUpperCase() || 'LB'
}

// ---- 数据获取：小组列表与帖子流 ----
async function loadPosts(id) {
  const seq = ++postSeq
  postsLoading.value = true
  postsError.value = ''
  posts.value = []
  try {
    const list = await get(`/community/groups/${id}/posts?limit=30`)
    if (seq === postSeq) posts.value = list || []
  } catch (e) {
    if (seq === postSeq) postsError.value = e.message
  } finally {
    if (seq === postSeq) postsLoading.value = false
  }
}

async function selectGroup(id) {
  if (selectedId.value === id) return
  selectedId.value = id
  pageError.value = ''
  draft.value = ''
  await loadPosts(id)
}

async function loadGroups() {
  groupsLoading.value = true
  groupsError.value = ''
  try {
    const list = await get('/community/groups')
    groups.value = list || []
    if (groups.value.length) await selectGroup(groups.value[0].id)
  } catch (e) {
    groupsError.value = e.message
  } finally {
    groupsLoading.value = false
  }
}

onMounted(loadGroups)

// ---- 交互：加入小组 / 发帖 / 点赞 ----
async function toggleJoin() {
  const g = selected.value
  if (!g || joining.value) return
  joining.value = true
  pageError.value = ''
  try {
    const r = await post(`/community/groups/${g.id}/join`)
    g.joined = r.joined
    g.members = r.members
  } catch (e) {
    pageError.value = e.message
  } finally {
    joining.value = false
  }
}

async function publish() {
  const text = draft.value.trim()
  if (!text || posting.value || !selected.value) return
  posting.value = true
  pageError.value = ''
  try {
    const p = await post(`/community/groups/${selected.value.id}/posts`, { text })
    posts.value.push(p)
    selected.value.posts = (selected.value.posts || 0) + 1
    selected.value.latest = { name: p.name, text: p.text, time: p.time }
    draft.value = ''
  } catch (e) {
    pageError.value = e.message
  } finally {
    posting.value = false
  }
}

async function toggleLike(p) {
  if (p._busy) return
  p._busy = true
  pageError.value = ''
  try {
    const r = await post(`/community/posts/${p.id}/like`)
    p.likes = r.likes
    p.liked = r.liked
  } catch (e) {
    pageError.value = e.message
  } finally {
    p._busy = false
  }
}
</script>

<template>
  <section class="view community-view">
    <div class="page-head community-page-head">
      <div>
        <div class="eyebrow">COMMUNITY</div>
        <h1>学习小组</h1>
        <div class="sub">和同路人一起打卡、提问、互相打气。一个人走得快，一群人走得远。</div>
      </div>
      <div class="head-actions">
        <span class="pill"><Icon name="users" size="sm" /> {{ groups.length }} 个小组</span>
      </div>
    </div>

    <div v-if="pageError" class="form-alert">{{ pageError }}</div>

    <div v-if="groupsLoading" class="state-block loading">加载中…</div>
    <div v-else-if="groupsError" class="state-block">
      <div class="state-ic"><Icon name="shield" /></div>
      <b>加载失败</b>
      <p>{{ groupsError }}</p>
      <button class="btn btn-ink" type="button" @click="loadGroups">重新加载</button>
    </div>
    <div v-else-if="!groups.length" class="state-block">
      <div class="state-ic"><Icon name="users" /></div>
      <b>还没有学习小组</b>
      <p>小组正在筹备中，稍后再来看看。</p>
    </div>

    <div v-else class="cm-layout">
      <!-- ===== 小组列表侧栏 ===== -->
      <div class="cm-side">
        <div class="cm-side-head">
          <h2>小组列表</h2>
          <span class="meta">{{ groups.length }} 个</span>
        </div>
        <button
          v-for="g in groups" :key="g.id" class="cm-group" type="button"
          :class="[toneClass(g.tone), { active: g.id === selectedId }]" @click="selectGroup(g.id)"
        >
          <span class="cm-group-mark"><b>{{ groupMark(g) }}</b></span>
          <span class="cm-group-copy">
            <span class="cm-group-top">
              <span class="cm-group-name">{{ g.name }}</span>
              <span v-if="g.joined" class="cm-joined">已加入</span>
            </span>
            <span class="en">{{ g.en }}</span>
            <span class="desc">{{ g.desc }}</span>
            <span class="meta-row">
              <span><Icon name="users" size="sm" /> {{ g.members }} 成员</span>
              <span>{{ g.posts }} 帖子</span>
            </span>
            <span v-if="g.latest" class="latest"><b>{{ g.latest.name }}</b>：{{ g.latest.text }}</span>
          </span>
        </button>
      </div>

      <!-- ===== 小组详情：发帖框 + 帖子流 ===== -->
      <div class="panel cm-panel">
        <template v-if="selected">
          <div class="cm-head">
            <div class="cm-title">
              <div class="eyebrow">{{ selected.en }}</div>
              <h2>{{ selected.name }}</h2>
              <div class="cm-meta">{{ selected.desc }} · {{ selected.members }} 位成员 · {{ selected.posts }} 条帖子</div>
            </div>
            <button
              class="btn cm-join" :class="{ joined: selected.joined }" type="button"
              :disabled="joining" @click="toggleJoin"
            >
              {{ selected.joined ? '已加入' : '加入小组' }}
            </button>
          </div>

          <div class="cm-composer">
            <textarea
              v-model="draft" maxlength="500" placeholder="分享你的学习心得、提问或打卡…"
              aria-label="发布帖子"
            ></textarea>
            <div class="cm-composer-foot">
              <span class="cm-count">{{ draftCount }} / 500</span>
              <button class="btn btn-ink" type="button" :disabled="posting || !draft.trim()" @click="publish">
                {{ posting ? '发布中…' : '发布' }}
              </button>
            </div>
          </div>

          <div v-if="postsLoading" class="state-block loading">加载帖子中…</div>
          <div v-else-if="postsError" class="state-block">
            <div class="state-ic"><Icon name="shield" /></div>
            <b>帖子加载失败</b>
            <p>{{ postsError }}</p>
            <button class="btn btn-soft" type="button" @click="loadPosts(selected.id)">重试</button>
          </div>
          <div v-else-if="!posts.length" class="cm-empty">还没有帖子，来发第一条吧。</div>
          <div v-else class="cm-posts">
            <div v-for="p in posts" :key="p.id" class="cm-post">
              <span class="avatar cm-ava">{{ initial(p.name) }}</span>
              <div class="cm-post-body">
                <div class="cm-post-top">
                  <b>{{ p.name }}</b>
                  <span v-if="p.mine" class="cm-mine">我</span>
                  <span class="time">{{ p.time }}</span>
                </div>
                <p>{{ p.text }}</p>
                <button class="cm-like" :class="{ liked: p.liked }" type="button" :disabled="p._busy" @click="toggleLike(p)">
                  <Icon name="star" size="sm" /> {{ p.likes }}
                </button>
              </div>
            </div>
          </div>
        </template>
        <div v-else class="cm-empty">从左侧选择一个小组开始交流。</div>
      </div>
    </div>
  </section>
</template>
