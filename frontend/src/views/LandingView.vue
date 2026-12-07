<!--
  文件：LandingView.vue
  职责：落地页/首页（未登录门面），展示品牌 Hero、考试覆盖条、六大功能、分级测评入口、精选课程与页脚（含回到顶部）
  路由：/
  关键区块：顶部导航、Hero 主视觉、考试覆盖条、功能网格、分级测评、精选课程、CTA 横幅、页脚回到顶部
-->
<script setup>
import { onMounted, ref } from 'vue'
import { get } from '../api/client'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'
import RingProgress from '../components/RingProgress.vue'

const auth = useAuthStore()
const backToTop = () => window.scrollTo({ top: 0, behavior: 'smooth' })

// ---- 课程数据：接口获取，失败时用静态兜底 ----
const FALLBACK_COURSES = [
  {
    slug: 'ielts-listening', title: '雅思听力 · 场景精听训练', badge: 'IELTS · B2–C1',
    cover: 'c1', lessons: 48, weeks: 12, progress: 68,
    desc: '覆盖租房、校园、旅行、学术讲座四大高频场景，逐句精听 + 同义替换训练。'
  },
  {
    slug: 'biz-speaking', title: '商务口语 · 会议与表达', badge: 'SPEAKING · B1–B2',
    cover: 'c2', lessons: 40, weeks: 10, progress: 42,
    desc: '从自我介绍到会议发言，真实职场场景角色扮演，AI 即时评分与纠音。'
  },
  {
    slug: 'cet4-sprint', title: '大学英语四级 · 12 周冲刺', badge: 'CET-4 · A2–B1',
    cover: 'c3', lessons: 60, weeks: 12, progress: 31,
    desc: '词汇、听力、阅读、写作、翻译五线并进，每周模考 + 错题闭环，稳步提分。'
  }
]

const courses = ref(FALLBACK_COURSES)
const coursesLoading = ref(true)

onMounted(async () => {
  try {
    const data = await get('/courses/')
    if (Array.isArray(data) && data.length) courses.value = data.slice(0, 3)
  } catch {
    // 后端未就绪或要求登录时使用静态兜底课程
    courses.value = FALLBACK_COURSES
  } finally {
    coursesLoading.value = false
  }
})

// ---- 六大功能卖点配置 ----
const FEATURES = [
  {
    num: '01', icon: 'target', bg: 'var(--teal-soft)', color: 'var(--teal-dark)',
    title: '分级测评，先知道自己在哪',
    desc: '听力、口语、词汇三项免费测评。做完给出 CEFR 等级、能力短板和下一步建议，不用注册也能测。'
  },
  {
    num: '02', icon: 'book', bg: 'var(--gold-soft)', color: '#98701E',
    title: '课程中心，按目标和水平选课',
    desc: '雅思、托福、四六级、商务与日常英语，全部按 CEFR 分级。课程目录、章节进度、讨论区都在一处。'
  },
  {
    num: '03', icon: 'layers', bg: 'var(--teal-soft)', color: 'var(--teal-dark)',
    title: '背单词，闪卡加听写',
    desc: '多本词书随时切换，单词详情、例句、记忆法齐全。闪卡学习配合遗忘曲线复习，还有听写练习检验记忆。'
  },
  {
    num: '04', icon: 'play', bg: 'var(--coral-soft)', color: 'var(--coral-dark)',
    title: '真题练习，按题型和年份筛',
    desc: '按科目、题型、等级、套数、月份和年份筛选试卷。计时作答、提交判分，错题与历史成绩自动留存。'
  },
  {
    num: '05', icon: 'mic', bg: 'var(--coral-soft)', color: 'var(--coral-dark)',
    title: '口语跟读，AI 逐句评分',
    desc: '原声示范可调速，逐句录音跟读。AI 从发音、流利度等维度评分，指出问题句子，历史记录可回看。'
  },
  {
    num: '06', icon: 'chart', bg: 'var(--gold-soft)', color: '#98701E',
    title: '学习报告，进步看得见',
    desc: '每日计划、连续天数、周学习时长、正确率、六维能力、课程进度与薄弱项，集中在一份报告里。'
  }
]

const WAVE = [10, 18, 8, 22, 14, 20, 9, 16, 12, 21, 7, 15]
</script>

<template>
  <div class="landing">
    <!-- ===== 顶部导航 ===== -->
    <nav class="land-nav">
      <router-link class="brand" to="/">
        <span class="brand-mark">
          <svg viewBox="0 0 24 24" fill="none"><path d="M4 17V8a8 8 0 0 1 16 0v9" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/><path d="M4 17h16" stroke="#EE6A4B" stroke-width="2" stroke-linecap="round"/><path d="M9 17v-5a3 3 0 0 1 6 0v5" stroke="#F6EFE4" stroke-width="2" stroke-linecap="round"/></svg>
        </span>
        <span><span class="brand-name">LinguaBridge</span><div class="brand-sub">语桥 · ENGLISH</div></span>
      </router-link>
      <div class="land-links">
        <a href="#features">学习功能</a>
        <a href="#assessment">分级测评</a>
        <a href="#courses">课程体系</a>
        <router-link to="/app/community">学习社区</router-link>
      </div>
      <div class="land-actions">
        <template v-if="auth.isLoggedIn">
          <router-link class="btn btn-ink" to="/app/dashboard">进入学习 <Icon name="arrow" size="sm" /></router-link>
        </template>
        <template v-else>
          <router-link class="text-link" to="/login">登录</router-link>
          <router-link class="btn btn-coral" to="/register">免费开始 <Icon name="arrow" size="sm" /></router-link>
        </template>
      </div>
    </nav>

    <!-- ===== Hero 主视觉（文案 + 今日练习卡） ===== -->
    <section class="hero">
      <div class="hero-copy">
        <div class="eyebrow">CEFR A1–C2 · 测 · 学 · 练 · 评</div>
        <h1>把英语，<br><span class="brush">学进生活里。<svg viewBox="0 0 240 12" preserveAspectRatio="none"><path d="M2 8c46-6 104-7 236-3" fill="none" stroke="#EE6A4B" stroke-width="5" stroke-linecap="round"/></svg></span></h1>
        <p class="hero-sub">从分级测评开始，把课程、词书、真题、口语跟读和学习报告连成一条路径。每天 20 分钟，知道今天学什么，也看得见自己走到哪。</p>
        <div class="hero-cta">
          <router-link class="btn btn-ink btn-lg" to="/register">开始学习 <Icon name="arrow" /></router-link>
          <router-link class="btn btn-ghost btn-lg" to="/assessment/listening"><Icon name="play" /> 先做分级测评</router-link>
        </div>
        <div class="hero-proof">
          <div class="avatar-stack"><span class="a1">L</span><span class="a2">M</span><span class="a3">Y</span><span class="a4">A</span><span style="background:#fff;color:var(--muted-2);border:1px solid var(--line)">+</span></div>
          <div class="proof-text"><b>6 大学习模块</b>覆盖测评、课程、词汇、真题、口语与报告<br>每天 20 分钟，<b style="color:var(--teal)">一条路径</b>走到你的目标</div>
        </div>
      </div>
      <div class="hero-stage">
        <div class="blob blob-a"></div><div class="blob blob-b"></div>
        <div class="stage-ring"></div>
        <div class="today-card">
          <div class="today-top">
            <div><div class="day">TODAY · 每日练习</div><h3>Your daily practice</h3></div>
            <span class="streak-pill"><Icon name="flame" size="sm" /> 18 天</span>
          </div>
          <div class="today-sentence">
            <div class="en">“Small steps, <em>every day</em>.”</div>
            <div class="cn">不积跬步，无以至千里。</div>
          </div>
          <div class="today-progress">
            <RingProgress :percent="68" :size="86" text="68%" sub="今日目标" />
            <div class="mini-stats">
              <div class="mini-row"><span>词汇复习</span><b>12 / 20</b></div>
              <div class="mini-row"><span>精听练习</span><b>1 篇</b></div>
              <div class="mini-row"><span>口语跟读</span><b>8 句</b></div>
            </div>
          </div>
        </div>
        <div class="float-card speak-float">
          <div class="float-head"><span class="float-icon"><Icon name="mic" size="sm" /></span> AI 口语评测</div>
          <div class="score-line"><b>86</b><span>/ 100 · 发音清晰</span></div>
          <div class="wave"><i v-for="(h, i) in WAVE" :key="i" :style="{ height: h + 'px' }"></i></div>
        </div>
      </div>
    </section>

    <!-- ===== 考试覆盖条 ===== -->
    <div class="exam-strip">
      <div class="exam-inner">
        <span class="exam-label">覆盖主流考试与场景</span>
        <div class="exam-items">
          <span>IELTS<small>雅思 · 6.5+</small></span>
          <span>TOEFL<small>托福 · 90+</small></span>
          <span>CET-4/6<small>四六级 · 冲刺</small></span>
          <span>BEC<small>商务英语</small></span>
          <span>Daily English<small>日常口语</small></span>
        </div>
      </div>
    </div>

    <!-- ===== 六大功能网格 ===== -->
    <section class="land-section" id="features">
      <div class="sec-head">
        <div><div class="eyebrow">WHAT YOU GET</div><h2>一套系统，覆盖学英语的每个环节。</h2><p>测评决定起点，课程提供内容，词书和真题负责练习，口语与报告负责反馈。六个模块，共用一份学习进度。</p></div>
      </div>
      <div class="feature-grid">
        <div v-for="f in FEATURES" :key="f.num" class="feature-card">
          <span class="num">{{ f.num }}</span>
          <div class="feature-ic" :style="{ background: f.bg, color: f.color }"><Icon :name="f.icon" size="lg" /></div>
          <h3>{{ f.title }}</h3>
          <p>{{ f.desc }}</p>
        </div>
      </div>
    </section>

    <!-- ===== 分级测评入口 ===== -->
    <section class="land-section assess-section" id="assessment">
      <div class="sec-head">
        <div><div class="eyebrow">FREE PLACEMENT TEST</div><h2>先测再学，起点不该靠猜。</h2><p>听力、口语、词汇量三项免费测评，测完立即给出 CEFR 等级与下一步学习建议。无需注册，随时可测。</p></div>
      </div>
      <div class="assess-grid">
        <router-link to="/assessment/listening" class="assess-card" style="--accent:var(--teal);--soft:var(--teal-soft)">
          <div class="assess-ic"><Icon name="play" size="lg" /></div>
          <h3>听力等级测评</h3>
          <p>听对话选答案，10 题测出你对真实语速、连读弱读的理解能力。</p>
          <span class="assess-go">开始测评 <Icon name="arrow" size="sm" /></span>
        </router-link>
        <router-link to="/assessment/speaking" class="assess-card" style="--accent:var(--coral-dark);--soft:var(--coral-soft)">
          <div class="assess-ic"><Icon name="mic" size="lg" /></div>
          <h3>口语等级测评</h3>
          <p>对着麦克风说英语，AI 语音识别评估发音、词汇量与流利度。</p>
          <span class="assess-go">开始测评 <Icon name="arrow" size="sm" /></span>
        </router-link>
        <router-link to="/assessment/vocabulary" class="assess-card" style="--accent:var(--gold);--soft:var(--gold-soft)">
          <div class="assess-ic"><Icon name="book" size="lg" /></div>
          <h3>词汇量等级测评</h3>
          <p>看单词选释义，15 题估算你的词汇量所处的 CEFR 等级。</p>
          <span class="assess-go">开始测评 <Icon name="arrow" size="sm" /></span>
        </router-link>
      </div>
    </section>

    <!-- ===== 精选课程 ===== -->
    <section class="land-section" id="courses" style="padding-top:12px">
      <div class="sec-head">
        <div><div class="eyebrow">COURSE PATHS</div><h2>从考试到日常，选一条现在最需要的路径。</h2><p>雅思、托福、四六级、商务口语和日常英语，全部按 CEFR 分级。课程可单独学，也能拼成完整的学习计划。</p></div>
      </div>
      <div v-if="coursesLoading" class="state-block loading">加载中…</div>
      <div v-else class="course-grid">
        <div
          v-for="c in courses" :key="c.slug" class="course-card"
          @click="$router.push(auth.isLoggedIn ? `/app/course/${c.slug}` : '/register')"
        >
          <div class="course-cover" :class="c.cover">
            <span class="course-badge">{{ c.badge }}</span>
            <div class="cover-title">{{ c.title.split('·')[0] }}<br>{{ c.title.split('·')[1] || '' }}</div>
          </div>
          <div class="course-body">
            <div class="course-meta"><span>{{ c.weeks }} 周</span><span>·</span><span>{{ c.lessons }} 节课</span></div>
            <h3>{{ c.title }}</h3>
            <p class="desc">{{ c.desc }}</p>
            <div class="course-foot"><span>{{ c.status === 'learning' ? `进度 ${c.progress}%` : '新课上线' }}</span><span style="font-weight:700;color:var(--ink)">了解详情 →</span></div>
          </div>
        </div>
      </div>
    </section>

    <!-- ===== CTA 横幅 + 页脚（回到顶部按钮） ===== -->
    <section class="land-section" style="padding-top:10px">
      <div class="cta-band">
        <div><h2>从一次测评开始，剩下的交给系统。</h2><p>测完有等级和建议，学完有进度和报告。注册后，课程、词书、真题、口语和社区都会出现在同一个学习台。</p></div>
        <router-link class="btn btn-coral btn-lg" :to="auth.isLoggedIn ? '/app/dashboard' : '/register'">开始学习 <Icon name="arrow" /></router-link>
      </div>
    </section>

    <footer class="land-footer">
      <span>© 2026 LinguaBridge 语桥 · 在线英语学习系统</span>
      <div class="footer-right">
        <span>隐私政策 · 用户协议 · 联系我们</span>
        <button type="button" class="footer-top" @click="backToTop">回到顶部 <Icon name="chevron" size="sm" /></button>
      </div>
    </footer>
  </div>
</template>
