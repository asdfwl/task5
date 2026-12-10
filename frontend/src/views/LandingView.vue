<!--
  文件：LandingView.vue
  职责：首页/落地页，基于 Play Tailwind 模板的版式与视觉风格改造为 LinguaBridge 语桥
  路由：/
  关键区块：吸顶导航、Hero、六大学习模块、分级测评、学习闭环、常见问题、CTA、页脚
  说明：按钮均连接到项目已有路由（登录/注册/测评/学习台/社区），文案与图片贴合项目真实功能
-->
<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import Icon from '../components/Icon.vue'

const auth = useAuthStore()

// ---- 导航吸顶 / 移动端菜单 / 回到顶部 ----
const sticky = ref(false)
const menuOpen = ref(false)
const showTop = ref(false)

function onScroll() {
  const y = window.scrollY
  sticky.value = y > 20
  showTop.value = y > 600
}

onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
  onScroll()
})
onUnmounted(() => window.removeEventListener('scroll', onScroll))

const backToTop = () => window.scrollTo({ top: 0, behavior: 'smooth' })
const closeMenu = () => { menuOpen.value = false }

// ---- 六大学习模块（对应系统真实功能） ----
const FEATURES = [
  {
    icon: 'target', title: '分级测评，先知道自己在哪',
    desc: '听力、口语、词汇三项测评。做完给出 CEFR 等级、能力短板和下一步建议，不用注册也能测。'
  },
  {
    icon: 'book', title: '课程中心，按目标和水平选课',
    desc: '雅思、托福、四六级、商务与日常英语，全部按 CEFR 分级。课程目录、章节进度、讨论区都在一处。'
  },
  {
    icon: 'layers', title: '背单词，闪卡加听写',
    desc: '多本词书随时切换，单词详情、例句、记忆法齐全。闪卡学习配合遗忘曲线复习，还有听写练习检验记忆。'
  },
  {
    icon: 'play', title: '真题练习，按题型和年份筛',
    desc: '按科目、题型、等级、套数、月份和年份筛选试卷。计时作答、提交判分，错题与历史成绩自动留存。'
  },
  {
    icon: 'mic', title: '口语跟读，AI 逐句评分',
    desc: '原声示范可调速，逐句录音跟读。AI 从发音、流利度等维度评分，指出问题句子，历史记录可回看。'
  },
  {
    icon: 'chart', title: '学习报告，进步看得见',
    desc: '每日计划、连续天数、周学习时长、正确率、六维能力、课程进度与薄弱项，集中在一份报告里。'
  }
]

// ---- 免费分级测评入口 ----
const ASSESSMENTS = [
  { icon: 'play', title: '听力等级测评', desc: '听对话选答案，测出你对真实语速、连读弱读的理解能力。', to: '/assessment/listening' },
  { icon: 'mic', title: '口语等级测评', desc: '对着麦克风说英语，评估发音、词汇量与流利度。', to: '/assessment/speaking' },
  { icon: 'book', title: '词汇量等级测评', desc: '看单词选释义，估算你的词汇量所处的 CEFR 等级。', to: '/assessment/vocabulary' }
]

// ---- 学习闭环 ----
const LOOP = [
  { step: '测', title: '分级测评', desc: '确定当前 CEFR 等级与薄弱项' },
  { step: '学', title: '课程学习', desc: '按目标选课，章节进度自动记录' },
  { step: '练', title: '词汇与真题', desc: '闪卡复习、真题计时作答与判分' },
  { step: '评', title: '报告复盘', desc: '学习时长、正确率与六维能力汇总' }
]

// ---- 常见问题（基于系统实际功能） ----
const FAQS = [
  {
    q: '需要注册才能使用吗？',
    a: '分级测评无需登录即可体验；课程、词书、真题、口语跟读、学习社区和学习报告需要登录后使用。'
  },
  {
    q: '测评结果包含什么？',
    a: '测评完成后给出 CEFR 等级、能力短板与下一步学习建议，帮助你决定从哪里开始学。'
  },
  {
    q: '支持哪些考试方向？',
    a: '课程覆盖雅思、托福、四六级、商务英语与日常口语，全部按 CEFR 难度分级，可单独学习，也能组合成学习计划。'
  },
  {
    q: '不同角色看到的界面一样吗？',
    a: '系统区分学生、教师与管理员三种角色：学生进入学习台，教师使用教师端管理课程与班级，管理员在管理端维护用户与内容。'
  }
]

const faqOpen = ref(0)
const toggleFaq = (i) => { faqOpen.value = faqOpen.value === i ? -1 : i }
</script>

<template>
  <div class="lp">
    <!-- ===== 导航栏 ===== -->
    <header class="lp-header" :class="{ sticky }">
      <div class="lp-container">
        <div class="lp-nav">
          <router-link class="lp-logo" to="/" @click="closeMenu">
            <span class="lp-logo-mark">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M4 17V8a8 8 0 0 1 16 0v9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M4 17h16" stroke="#13C296" stroke-width="2" stroke-linecap="round"/>
                <path d="M9 17v-5a3 3 0 0 1 6 0v5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </span>
            <span class="lp-logo-text">
              <b>LinguaBridge</b>
              <small>语桥 · ENGLISH</small>
            </span>
          </router-link>

          <button class="lp-toggle" :class="{ open: menuOpen }" aria-label="展开菜单" @click="menuOpen = !menuOpen">
            <span></span><span></span><span></span>
          </button>

          <nav class="lp-menu" :class="{ open: menuOpen }">
            <a href="#features" @click="closeMenu">学习功能</a>
            <a href="#assessment" @click="closeMenu">分级测评</a>
            <a href="#loop" @click="closeMenu">学习闭环</a>
            <a href="#faq" @click="closeMenu">常见问题</a>
            <router-link to="/app/community" @click="closeMenu">学习社区</router-link>
          </nav>

          <div class="lp-actions">
            <template v-if="auth.isLoggedIn">
              <router-link class="lp-btn lp-btn-primary" to="/app/dashboard">
                进入学习台 <Icon name="arrow" size="sm" />
              </router-link>
            </template>
            <template v-else>
              <router-link class="lp-login" to="/login">登录</router-link>
              <router-link class="lp-btn lp-btn-primary" to="/register">免费注册</router-link>
            </template>
          </div>
        </div>
      </div>
    </header>

    <!-- ===== Hero ===== -->
    <section id="home" class="lp-hero">
      <div class="lp-hero-bg" aria-hidden="true">
        <span class="g1"></span><span class="g2"></span>
      </div>
      <div class="lp-container">
        <div class="lp-hero-inner">
          <span class="lp-eyebrow">CEFR A1–C2 · 测 · 学 · 练 · 评</span>
          <h1>把英语，学进生活里。</h1>
          <p class="lp-hero-sub">
            从分级测评开始，把课程、词书、真题、口语跟读和学习报告连成一条路径。
            每天 20 分钟，知道今天学什么，也看得见自己走到哪。
          </p>
          <div class="lp-hero-cta">
            <router-link class="lp-btn lp-btn-light" :to="auth.isLoggedIn ? '/app/dashboard' : '/register'">
              开始学习 <Icon name="arrow" size="sm" />
            </router-link>
            <router-link class="lp-btn lp-btn-glass" to="/assessment/listening">
              <Icon name="play" size="sm" /> 免费分级测评
            </router-link>
          </div>
          <ul class="lp-hero-tags">
            <li><Icon name="target" size="sm" /> 分级测评</li>
            <li><Icon name="book" size="sm" /> 课程中心</li>
            <li><Icon name="layers" size="sm" /> 词汇闪卡</li>
            <li><Icon name="play" size="sm" /> 真题练习</li>
            <li><Icon name="mic" size="sm" /> 口语跟读</li>
            <li><Icon name="chart" size="sm" /> 学习报告</li>
          </ul>
        </div>
      </div>
      <div class="lp-hero-wave" aria-hidden="true"></div>
    </section>

    <!-- ===== 六大学习模块 ===== -->
    <section id="features" class="lp-section">
      <div class="lp-container">
        <div class="lp-head">
          <span class="lp-eyebrow lp-eyebrow-dark">WHAT YOU GET</span>
          <h2>一套系统，覆盖学英语的每个环节。</h2>
          <p>测评决定起点，课程提供内容，词书和真题负责练习，口语与报告负责反馈。六个模块，共用一份学习进度。</p>
        </div>
        <div class="lp-grid lp-grid-3">
          <article v-for="(f, i) in FEATURES" :key="f.title" class="lp-card lp-feature">
            <span class="lp-num">{{ String(i + 1).padStart(2, '0') }}</span>
            <span class="lp-ic"><Icon :name="f.icon" size="lg" /></span>
            <h3>{{ f.title }}</h3>
            <p>{{ f.desc }}</p>
          </article>
        </div>
      </div>
    </section>

    <!-- ===== 分级测评 ===== -->
    <section id="assessment" class="lp-section lp-section-gray">
      <div class="lp-container">
        <div class="lp-head">
          <span class="lp-eyebrow lp-eyebrow-dark">FREE PLACEMENT TEST</span>
          <h2>先测再学，起点不该靠猜。</h2>
          <p>听力、口语、词汇量三项测评，测完给出 CEFR 等级与下一步建议，无需注册即可体验。</p>
        </div>
        <div class="lp-grid lp-grid-3">
          <router-link v-for="a in ASSESSMENTS" :key="a.to" :to="a.to" class="lp-card lp-assess">
            <span class="lp-ic lp-ic-green"><Icon :name="a.icon" size="lg" /></span>
            <h3>{{ a.title }}</h3>
            <p>{{ a.desc }}</p>
            <span class="lp-go">开始测评 <Icon name="arrow" size="sm" /></span>
          </router-link>
        </div>
      </div>
    </section>

    <!-- ===== 学习闭环 ===== -->
    <section id="loop" class="lp-section">
      <div class="lp-container">
        <div class="lp-about">
          <div class="lp-about-copy">
            <span class="lp-eyebrow lp-eyebrow-dark">HOW IT WORKS</span>
            <h2>从测评到报告，形成一条完整的学习闭环。</h2>
            <p>
              LinguaBridge 语桥是一套在线英语学习系统：测评定位水平，课程提供分级内容，
              词书与真题负责练习，口语跟读与学习报告负责反馈。所有进度汇总在同一个学习台里。
            </p>
            <ul class="lp-checks">
              <li><Icon name="check" size="sm" /> 按 CEFR 分级的课程与练习</li>
              <li><Icon name="check" size="sm" /> 词汇、真题、口语共用同一份学习记录</li>
              <li><Icon name="check" size="sm" /> 学习报告汇总时长、正确率与能力短板</li>
            </ul>
            <router-link class="lp-btn lp-btn-primary" :to="auth.isLoggedIn ? '/app/dashboard' : '/register'">
              进入学习台 <Icon name="arrow" size="sm" />
            </router-link>
          </div>
          <div class="lp-loop">
            <div v-for="item in LOOP" :key="item.step" class="lp-loop-item">
              <span class="lp-loop-step">{{ item.step }}</span>
              <div>
                <b>{{ item.title }}</b>
                <p>{{ item.desc }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ===== 常见问题 ===== -->
    <section id="faq" class="lp-section lp-section-gray">
      <div class="lp-container">
        <div class="lp-head">
          <span class="lp-eyebrow lp-eyebrow-dark">FAQ</span>
          <h2>常见问题</h2>
          <p>关于使用方式、测评内容与角色分工，这里有最直接的说明。</p>
        </div>
        <div class="lp-faq">
          <div v-for="(item, i) in FAQS" :key="item.q" class="lp-faq-item" :class="{ open: faqOpen === i }">
            <button type="button" class="lp-faq-q" @click="toggleFaq(i)">
              <span>{{ item.q }}</span>
              <Icon name="plus" size="sm" />
            </button>
            <div class="lp-faq-a"><p>{{ item.a }}</p></div>
          </div>
        </div>
      </div>
    </section>

    <!-- ===== CTA ===== -->
    <section class="lp-section lp-cta-wrap">
      <div class="lp-container">
        <div class="lp-cta">
          <div>
            <h2>从一次测评开始，剩下的交给系统。</h2>
            <p>测完有等级和建议，学完有进度和报告。注册后，课程、词书、真题、口语和社区都会出现在同一个学习台。</p>
          </div>
          <router-link class="lp-btn lp-btn-light lp-btn-lg" :to="auth.isLoggedIn ? '/app/dashboard' : '/register'">
            开始学习 <Icon name="arrow" size="sm" />
          </router-link>
        </div>
      </div>
    </section>

    <!-- ===== 页脚 ===== -->
    <footer class="lp-footer">
      <div class="lp-container">
        <div class="lp-footer-top">
          <div class="lp-footer-brand">
            <span class="lp-logo-mark">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M4 17V8a8 8 0 0 1 16 0v9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M4 17h16" stroke="#13C296" stroke-width="2" stroke-linecap="round"/>
                <path d="M9 17v-5a3 3 0 0 1 6 0v5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </span>
            <div>
              <b>LinguaBridge 语桥</b>
              <p>在线英语学习系统 · 测 · 学 · 练 · 评</p>
            </div>
          </div>
          <nav class="lp-footer-links">
            <a href="#features">学习功能</a>
            <a href="#assessment">分级测评</a>
            <a href="#faq">常见问题</a>
            <router-link to="/login">登录</router-link>
            <router-link to="/register">注册</router-link>
          </nav>
        </div>
        <div class="lp-footer-bottom">
          <span>© 2026 LinguaBridge 语桥 · 在线英语学习系统</span>
          <button type="button" class="lp-top" @click="backToTop">回到顶部 <Icon name="chevron" size="sm" /></button>
        </div>
      </div>
    </footer>

    <!-- 悬浮回到顶部 -->
    <transition name="lp-fade">
      <button v-show="showTop" type="button" class="lp-backtop" aria-label="回到顶部" @click="backToTop">
        <Icon name="chevron" size="sm" />
      </button>
    </transition>
  </div>
</template>

<style scoped>
/* ===== 模板色板（Play Tailwind） ===== */
.lp {
  --primary: #3758F9;
  --primary-dark: #1B44C8;
  --secondary: #13C296;
  --dark: #111928;
  --body: #637381;
  --stroke: #DFE4EA;
  --gray-1: #F9FAFB;
  --gray-2: #F3F4F6;
  --shadow-1: 0 1px 3px rgba(166, 175, 195, .4);
  --shadow-2: 0 5px 12px rgba(0, 0, 0, .1);
  --shadow-soft: 0 10px 30px rgba(92, 115, 160, .12);
  font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', system-ui, -apple-system, sans-serif;
  color: var(--dark);
  background: #fff;
  overflow-x: hidden;
}

.lp-container { width: 100%; max-width: 1140px; margin: 0 auto; padding: 0 16px; }

/* ===== 导航 ===== */
.lp-header {
  position: absolute; top: 0; left: 0; z-index: 40; width: 100%;
  transition: background .3s ease, box-shadow .3s ease, padding .3s ease;
}
.lp-header.sticky {
  position: fixed; background: rgba(255,255,255,.85); backdrop-filter: blur(8px);
  box-shadow: inset 0 -1px 0 rgba(0,0,0,.08);
}
.lp-nav { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 14px 0; }
.lp-logo { display: flex; align-items: center; gap: 10px; text-decoration: none; color: #fff; }
.lp-header.sticky .lp-logo { color: var(--dark); }
.lp-logo-mark {
  display: grid; place-items: center; width: 40px; height: 40px; border-radius: 10px;
  background: rgba(255,255,255,.18); color: currentColor;
}
.lp-header.sticky .lp-logo-mark { background: rgba(55,88,249,.1); color: var(--primary); }
.lp-logo-mark svg { width: 24px; height: 24px; }
.lp-logo-text b { display: block; font-size: 18px; line-height: 1.1; letter-spacing: .2px; }
.lp-logo-text small { display: block; font-size: 11px; opacity: .7; letter-spacing: 1.6px; }

.lp-menu { display: flex; align-items: center; gap: 30px; }
.lp-menu a {
  color: rgba(255,255,255,.85); text-decoration: none; font-size: 16px; font-weight: 500;
  transition: color .2s ease, opacity .2s ease;
}
.lp-menu a:hover { color: #fff; opacity: 1; }
.lp-header.sticky .lp-menu a { color: var(--dark); }
.lp-header.sticky .lp-menu a:hover { color: var(--primary); }

.lp-actions { display: flex; align-items: center; gap: 22px; }
.lp-login { color: #fff; text-decoration: none; font-size: 16px; font-weight: 500; }
.lp-header.sticky .lp-login { color: var(--dark); }
.lp-header.sticky .lp-login:hover { color: var(--primary); }

.lp-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  padding: 12px 26px; border-radius: 8px; font-size: 16px; font-weight: 500;
  text-decoration: none; border: 0; cursor: pointer; transition: all .3s ease;
}
.lp-btn-primary { background: var(--primary); color: #fff; box-shadow: var(--shadow-1); }
.lp-btn-primary:hover { background: var(--primary-dark); }
.lp-btn-light { background: #fff; color: var(--dark); box-shadow: var(--shadow-1); }
.lp-btn-light:hover { background: var(--gray-2); color: var(--body); }
.lp-btn-glass { background: rgba(255,255,255,.14); color: #fff; }
.lp-btn-glass:hover { background: #fff; color: var(--dark); }
.lp-btn-lg { padding: 15px 32px; }

.lp-toggle {
  display: none; flex-direction: column; gap: 6px; padding: 8px; border: 0;
  background: transparent; cursor: pointer;
}
.lp-toggle span { display: block; width: 28px; height: 2px; background: #fff; transition: all .3s ease; }
.lp-header.sticky .lp-toggle span { background: var(--dark); }

/* ===== Hero ===== */
.lp-hero {
  position: relative; overflow: hidden; background: var(--primary);
  padding: 170px 0 150px; color: #fff;
}
.lp-hero-bg { position: absolute; inset: 0; pointer-events: none; }
.lp-hero-bg .g1 {
  position: absolute; width: 720px; height: 720px; right: -180px; top: -260px; border-radius: 50%;
  background: radial-gradient(circle, rgba(19,194,150,.45), transparent 62%);
}
.lp-hero-bg .g2 {
  position: absolute; width: 620px; height: 620px; left: -220px; bottom: -320px; border-radius: 50%;
  background: radial-gradient(circle, rgba(255,255,255,.22), transparent 65%);
}
.lp-hero-inner { position: relative; max-width: 820px; margin: 0 auto; text-align: center; }
.lp-eyebrow {
  display: inline-block; font-size: 13px; font-weight: 600; letter-spacing: 2px;
  text-transform: uppercase; color: rgba(255,255,255,.85); margin-bottom: 18px;
}
.lp-eyebrow-dark { color: var(--primary); }
.lp-hero h1 {
  margin: 0 0 20px; font-size: 48px; line-height: 1.2; font-weight: 800; letter-spacing: -.5px;
}
.lp-hero-sub {
  max-width: 640px; margin: 0 auto 34px; font-size: 18px; line-height: 1.65;
  color: rgba(255,255,255,.86); font-weight: 400;
}
.lp-hero-cta { display: flex; flex-wrap: wrap; gap: 16px; justify-content: center; }
.lp-hero-tags {
  display: flex; flex-wrap: wrap; gap: 12px; justify-content: center;
  list-style: none; margin: 46px 0 0; padding: 0;
}
.lp-hero-tags li {
  display: inline-flex; align-items: center; gap: 6px; padding: 8px 16px;
  border-radius: 999px; background: rgba(255,255,255,.13); font-size: 14px; color: #fff;
}
.lp-hero-tags :deep(svg) { opacity: .9; }
.lp-hero-wave {
  position: absolute; bottom: -1px; left: 0; width: 100%; height: 70px;
  background: linear-gradient(to bottom, transparent, rgba(255,255,255,.06));
}

/* ===== 通用区块 ===== */
.lp-section { padding: 96px 0; }
.lp-section-gray { background: var(--gray-1); }
.lp-head { max-width: 720px; margin: 0 auto 56px; text-align: center; }
.lp-head h2 { font-size: 34px; line-height: 1.3; font-weight: 700; margin: 0 0 16px; }
.lp-head p { font-size: 16px; line-height: 1.75; color: var(--body); margin: 0; }

.lp-grid { display: grid; gap: 24px; }
.lp-grid-3 { grid-template-columns: repeat(3, 1fr); }

.lp-card {
  position: relative; background: #fff; border: 1px solid var(--stroke); border-radius: 12px;
  padding: 34px 28px; transition: all .3s ease;
}
.lp-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-soft); border-color: transparent; }
.lp-num {
  position: absolute; top: 20px; right: 24px; font-size: 26px; font-weight: 800;
  color: var(--gray-2);
}
.lp-ic {
  display: grid; place-items: center; width: 56px; height: 56px; border-radius: 12px;
  background: rgba(55,88,249,.1); color: var(--primary); margin-bottom: 22px;
}
.lp-ic-green { background: rgba(19,194,150,.12); color: var(--secondary); }
.lp-card h3 { font-size: 19px; line-height: 1.45; margin: 0 0 10px; font-weight: 600; }
.lp-card p { font-size: 15px; line-height: 1.75; color: var(--body); margin: 0; }

.lp-assess { display: block; text-decoration: none; color: inherit; }
.lp-go {
  display: inline-flex; align-items: center; gap: 6px; margin-top: 20px;
  font-size: 15px; font-weight: 600; color: var(--primary);
}

/* ===== 学习闭环 ===== */
.lp-about { display: grid; grid-template-columns: 1.05fr .95fr; gap: 56px; align-items: center; }
.lp-about-copy h2 { font-size: 34px; line-height: 1.3; margin: 0 0 18px; }
.lp-about-copy > p { font-size: 16px; line-height: 1.8; color: var(--body); margin: 0 0 24px; }
.lp-checks { list-style: none; margin: 0 0 30px; padding: 0; display: grid; gap: 12px; }
.lp-checks li { display: flex; align-items: center; gap: 10px; font-size: 15px; color: var(--dark); }
.lp-checks :deep(svg) { color: var(--secondary); flex-shrink: 0; }

.lp-loop { display: grid; gap: 14px; }
.lp-loop-item {
  display: flex; align-items: flex-start; gap: 16px; padding: 20px 22px;
  background: #fff; border: 1px solid var(--stroke); border-radius: 12px;
  box-shadow: var(--shadow-1);
}
.lp-loop-step {
  display: grid; place-items: center; flex-shrink: 0; width: 42px; height: 42px;
  border-radius: 10px; background: var(--primary); color: #fff; font-weight: 700; font-size: 16px;
}
.lp-loop-item b { display: block; font-size: 16px; margin-bottom: 4px; }
.lp-loop-item p { margin: 0; font-size: 14px; color: var(--body); line-height: 1.6; }

/* ===== FAQ ===== */
.lp-faq { max-width: 820px; margin: 0 auto; display: grid; gap: 14px; }
.lp-faq-item { background: #fff; border: 1px solid var(--stroke); border-radius: 10px; overflow: hidden; }
.lp-faq-q {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  width: 100%; padding: 20px 24px; border: 0; background: transparent;
  font-size: 16px; font-weight: 600; color: var(--dark); text-align: left; cursor: pointer;
}
.lp-faq-q :deep(svg) { color: var(--primary); transition: transform .3s ease; flex-shrink: 0; }
.lp-faq-item.open .lp-faq-q :deep(svg) { transform: rotate(45deg); }
.lp-faq-a { max-height: 0; overflow: hidden; transition: max-height .3s ease; }
.lp-faq-item.open .lp-faq-a { max-height: 420px; }
.lp-faq-a p { margin: 0; padding: 0 24px 22px; font-size: 15px; line-height: 1.75; color: var(--body); }

/* ===== CTA ===== */
.lp-cta-wrap { padding-top: 20px; padding-bottom: 96px; }
.lp-cta {
  display: flex; align-items: center; justify-content: space-between; gap: 32px;
  padding: 56px; border-radius: 16px; background: var(--primary); color: #fff;
  background-image: radial-gradient(circle at 90% -20%, rgba(19,194,150,.5), transparent 55%);
}
.lp-cta h2 { font-size: 30px; line-height: 1.35; margin: 0 0 12px; }
.lp-cta p { margin: 0; font-size: 16px; line-height: 1.7; color: rgba(255,255,255,.85); max-width: 640px; }

/* ===== 页脚 ===== */
.lp-footer { background: var(--dark); color: #fff; padding: 64px 0 28px; }
.lp-footer-top {
  display: flex; align-items: flex-start; justify-content: space-between; gap: 40px;
  padding-bottom: 36px; border-bottom: 1px solid rgba(255,255,255,.1);
}
.lp-footer-brand { display: flex; align-items: center; gap: 14px; }
.lp-footer-brand .lp-logo-mark { background: rgba(255,255,255,.1); }
.lp-footer-brand b { font-size: 18px; }
.lp-footer-brand p { margin: 4px 0 0; font-size: 13px; color: rgba(255,255,255,.55); }
.lp-footer-links { display: flex; flex-wrap: wrap; gap: 26px; }
.lp-footer-links a {
  color: rgba(255,255,255,.7); text-decoration: none; font-size: 15px; transition: color .2s ease;
}
.lp-footer-links a:hover { color: #fff; }
.lp-footer-bottom {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding-top: 24px; font-size: 14px; color: rgba(255,255,255,.55);
}
.lp-top {
  display: inline-flex; align-items: center; gap: 4px; border: 0; background: transparent;
  color: rgba(255,255,255,.75); font-size: 14px; cursor: pointer;
}
.lp-top :deep(svg) { transform: rotate(-90deg); }
.lp-top:hover { color: #fff; }

.lp-backtop {
  position: fixed; right: 24px; bottom: 28px; z-index: 50; width: 44px; height: 44px;
  display: grid; place-items: center; border: 0; border-radius: 10px; cursor: pointer;
  background: var(--primary); color: #fff; box-shadow: var(--shadow-2);
}
.lp-backtop :deep(svg) { transform: rotate(-90deg); }

.lp-fade-enter-active, .lp-fade-leave-active { transition: opacity .25s ease; }
.lp-fade-enter-from, .lp-fade-leave-to { opacity: 0; }

/* ===== 响应式 ===== */
@media (max-width: 960px) {
  .lp-menu, .lp-actions { display: none; }
  .lp-toggle { display: flex; }
  .lp-menu.open {
    display: flex; flex-direction: column; align-items: flex-start; gap: 16px;
    position: absolute; top: 100%; right: 16px; width: 240px; padding: 22px;
    background: #fff; border-radius: 10px; box-shadow: var(--shadow-2);
  }
  .lp-menu.open a { color: var(--dark); }
  .lp-header:not(.sticky) .lp-menu.open a { color: var(--dark); }
  .lp-toggle.open span:nth-child(1) { transform: translateY(8px) rotate(45deg); }
  .lp-toggle.open span:nth-child(2) { opacity: 0; }
  .lp-toggle.open span:nth-child(3) { transform: translateY(-8px) rotate(-45deg); }
  .lp-hero { padding: 140px 0 120px; }
  .lp-hero h1 { font-size: 36px; }
  .lp-grid-3 { grid-template-columns: repeat(2, 1fr); }
  .lp-about { grid-template-columns: 1fr; gap: 36px; }
  .lp-cta { flex-direction: column; align-items: flex-start; padding: 40px 28px; }
}

@media (max-width: 720px) {
  .lp-section { padding: 68px 0; }
  .lp-hero { padding: 120px 0 100px; }
  .lp-hero h1 { font-size: 30px; }
  .lp-hero-sub { font-size: 16px; }
  .lp-head h2, .lp-about-copy h2 { font-size: 26px; }
  .lp-grid-3 { grid-template-columns: 1fr; }
  .lp-footer-top { flex-direction: column; }
  .lp-footer-links { gap: 18px; }
  .lp-footer-bottom { flex-direction: column; align-items: flex-start; }
  .lp-cta h2 { font-size: 24px; }
}
</style>
