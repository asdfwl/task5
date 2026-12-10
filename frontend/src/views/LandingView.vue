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
/* ===== 设计令牌：对齐系统 main.css（米白 / 深藏青 / 珊瑚 / 青绿） ===== */
.lp {
  --ink: #12263A;
  --ink-2: #1E3A53;
  --ink-3: #2C4A63;
  --paper: #F7F3EB;
  --paper-2: #FBF8F2;
  --card: #FFFFFF;
  --line: #E7E0D4;
  --line-2: #EFEAE0;
  --coral: #EE6A4B;
  --coral-dark: #D95334;
  --coral-soft: #FCE8E1;
  --teal: #1D9C8A;
  --teal-dark: #147A6C;
  --teal-soft: #E1F3EE;
  --gold: #DFA53C;
  --gold-soft: #FAF0D9;
  --muted: #5B6C79;
  --muted-2: #8A96A1;
  --r-md: 16px;
  --r-lg: 22px;
  --shadow: 0 18px 50px rgba(18, 38, 58, .09);
  --shadow-sm: 0 8px 24px rgba(18, 38, 58, .07);
  --shadow-lg: 0 26px 64px rgba(18, 38, 58, .13);
  --shadow-btn: 0 9px 22px rgba(18, 38, 58, .16);
  --shadow-btn-coral: 0 9px 22px rgba(238, 106, 75, .24);

  font-family: "Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI", sans-serif;
  color: var(--ink);
  background: var(--paper);
  overflow-x: hidden;
}

.lp-container { width: 100%; max-width: 1140px; margin: 0 auto; padding: 0 24px; }

/* ===== 通用文字 ===== */
.lp-eyebrow {
  display: inline-block; margin-bottom: 14px;
  font-size: 11.5px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase;
  color: var(--coral);
}
.lp-eyebrow-dark { color: var(--coral); }

/* ===== 按钮：沿用系统的胶囊按钮 ===== */
.lp-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  height: 46px; padding: 0 24px; border-radius: 999px;
  font-size: 13.5px; font-weight: 700; text-decoration: none; border: 0;
  cursor: pointer; transition: .2s; white-space: nowrap; font-family: inherit;
}
.lp-btn-primary { background: var(--ink); color: #fff; box-shadow: var(--shadow-btn); }
.lp-btn-primary:hover { background: var(--ink-2); transform: translateY(-1px); }
.lp-btn-light { background: var(--coral); color: #fff; box-shadow: var(--shadow-btn-coral); }
.lp-btn-light:hover { background: var(--coral-dark); transform: translateY(-1px); }
.lp-btn-glass {
  background: rgba(255, 255, 255, .55); color: var(--ink);
  border: 1px solid #CFC6B8;
}
.lp-btn-glass:hover { background: #fff; }
.lp-btn-lg { height: 50px; padding: 0 28px; font-size: 14.5px; }

/* ===== 导航 ===== */
.lp-header {
  position: absolute; top: 0; left: 0; z-index: 40; width: 100%;
  transition: background .3s ease, box-shadow .3s ease;
}
.lp-header.sticky {
  position: fixed; background: rgba(247, 243, 235, .9);
  backdrop-filter: blur(10px);
  box-shadow: 0 1px 0 var(--line);
}
.lp-nav { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 16px 0; }
.lp-logo { display: flex; align-items: center; gap: 11px; text-decoration: none; color: var(--ink); }
.lp-logo-mark {
  display: grid; place-items: center; width: 40px; height: 40px; border-radius: 12px;
  background: var(--ink); color: #fff;
}
.lp-logo-mark svg { width: 23px; height: 23px; }
.lp-logo-text b { display: block; font-size: 17px; line-height: 1.15; letter-spacing: .2px; color: var(--ink); }
.lp-logo-text small { display: block; font-size: 10.5px; color: var(--muted-2); letter-spacing: 1.8px; }

.lp-menu { display: flex; align-items: center; gap: 28px; }
.lp-menu a {
  color: var(--muted); text-decoration: none; font-size: 14px; font-weight: 600;
  transition: color .2s ease;
}
.lp-menu a:hover { color: var(--ink); }

.lp-actions { display: flex; align-items: center; gap: 18px; }
.lp-login { color: var(--ink); text-decoration: none; font-size: 14px; font-weight: 600; }
.lp-login:hover { color: var(--coral); }

.lp-toggle { display: none; flex-direction: column; gap: 6px; padding: 8px; border: 0; background: transparent; cursor: pointer; }
.lp-toggle span { display: block; width: 26px; height: 2px; background: var(--ink); border-radius: 2px; transition: all .3s ease; }

/* ===== Hero ===== */
.lp-hero {
  position: relative; overflow: hidden; background: var(--paper);
  padding: 168px 0 132px; color: var(--ink);
  border-bottom: 1px solid var(--line-2);
}
.lp-hero-bg { position: absolute; inset: 0; pointer-events: none; }
.lp-hero-bg .g1 {
  position: absolute; width: 620px; height: 620px; right: -170px; top: -240px; border-radius: 50%;
  background: radial-gradient(circle, rgba(238, 106, 75, .16), transparent 64%);
}
.lp-hero-bg .g2 {
  position: absolute; width: 560px; height: 560px; left: -200px; bottom: -280px; border-radius: 50%;
  background: radial-gradient(circle, rgba(29, 156, 138, .15), transparent 66%);
}
.lp-hero-inner { position: relative; max-width: 820px; margin: 0 auto; text-align: center; }
.lp-hero h1 {
  margin: 0 0 20px; font-size: 50px; line-height: 1.18; font-weight: 800;
  letter-spacing: -1px; color: var(--ink);
}
.lp-hero-sub {
  max-width: 620px; margin: 0 auto 34px; font-size: 16.5px; line-height: 1.8;
  color: var(--muted); font-weight: 400;
}
.lp-hero-cta { display: flex; flex-wrap: wrap; gap: 14px; justify-content: center; }
.lp-hero-tags {
  display: flex; flex-wrap: wrap; gap: 10px; justify-content: center;
  list-style: none; margin: 44px 0 0; padding: 0;
}
.lp-hero-tags li {
  display: inline-flex; align-items: center; gap: 7px; padding: 9px 15px;
  border-radius: 999px; background: #fff; border: 1px solid var(--line);
  font-size: 12.5px; font-weight: 600; color: var(--muted);
}
.lp-hero-tags :deep(svg) { color: var(--teal); }

/* ===== 区块 ===== */
.lp-section { padding: 92px 0; background: var(--paper); }
.lp-section-gray { background: var(--paper-2); border-top: 1px solid var(--line-2); border-bottom: 1px solid var(--line-2); }
.lp-head { max-width: 700px; margin: 0 auto 52px; text-align: center; }
.lp-head h2 { font-size: 32px; line-height: 1.32; font-weight: 800; letter-spacing: -.5px; margin: 0 0 14px; color: var(--ink); }
.lp-head p { font-size: 15px; line-height: 1.8; color: var(--muted); margin: 0; }

.lp-grid { display: grid; gap: 22px; }
.lp-grid-3 { grid-template-columns: repeat(3, 1fr); }

.lp-card {
  position: relative; background: var(--card); border: 1px solid var(--line);
  border-radius: var(--r-md); padding: 32px 26px;
  box-shadow: var(--shadow-sm); transition: .25s;
}
.lp-card:hover { transform: translateY(-4px); box-shadow: var(--shadow); border-color: #DCD3C4; }
.lp-num {
  position: absolute; top: 22px; right: 24px;
  font-size: 24px; font-weight: 800; color: var(--line-2); letter-spacing: -.5px;
}
.lp-ic {
  display: grid; place-items: center; width: 52px; height: 52px; border-radius: 14px;
  background: var(--teal-soft); color: var(--teal-dark); margin-bottom: 20px;
}
.lp-ic-green { background: var(--gold-soft); color: #98701E; }
.lp-feature:nth-child(2n) .lp-ic { background: var(--coral-soft); color: var(--coral-dark); }
.lp-feature:nth-child(3n) .lp-ic { background: var(--gold-soft); color: #98701E; }
.lp-card h3 { font-size: 17px; line-height: 1.5; margin: 0 0 9px; font-weight: 800; color: var(--ink); }
.lp-card p { font-size: 13.5px; line-height: 1.8; color: var(--muted); margin: 0; }

.lp-assess { display: block; text-decoration: none; color: inherit; }
.lp-assess:hover { border-color: #EFD8CA; }
.lp-go {
  display: inline-flex; align-items: center; gap: 5px; margin-top: 18px;
  font-size: 12.5px; font-weight: 700; color: var(--teal-dark);
}

/* ===== 学习闭环 ===== */
.lp-about { display: grid; grid-template-columns: 1.05fr .95fr; gap: 54px; align-items: center; }
.lp-about-copy h2 { font-size: 32px; line-height: 1.34; letter-spacing: -.5px; margin: 0 0 16px; color: var(--ink); }
.lp-about-copy > p { font-size: 15px; line-height: 1.85; color: var(--muted); margin: 0 0 22px; }
.lp-checks { list-style: none; margin: 0 0 28px; padding: 0; display: grid; gap: 11px; }
.lp-checks li { display: flex; align-items: center; gap: 9px; font-size: 13.5px; font-weight: 600; color: var(--ink-3); }
.lp-checks :deep(svg) { color: var(--teal); flex-shrink: 0; }

.lp-loop { display: grid; gap: 12px; }
.lp-loop-item {
  display: flex; align-items: flex-start; gap: 15px; padding: 18px 20px;
  background: #fff; border: 1px solid var(--line); border-radius: var(--r-md);
  box-shadow: var(--shadow-sm);
}
.lp-loop-step {
  display: grid; place-items: center; flex-shrink: 0; width: 40px; height: 40px;
  border-radius: 12px; background: var(--ink); color: #fff; font-weight: 800; font-size: 15px;
}
.lp-loop-item b { display: block; font-size: 14.5px; margin-bottom: 3px; color: var(--ink); }
.lp-loop-item p { margin: 0; font-size: 12.5px; color: var(--muted); line-height: 1.65; }

/* ===== FAQ ===== */
.lp-faq { max-width: 800px; margin: 0 auto; display: grid; gap: 12px; }
.lp-faq-item { background: #fff; border: 1px solid var(--line); border-radius: var(--r-md); overflow: hidden; box-shadow: var(--shadow-sm); }
.lp-faq-q {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  width: 100%; padding: 19px 22px; border: 0; background: transparent;
  font-size: 14.5px; font-weight: 700; color: var(--ink); text-align: left;
  cursor: pointer; font-family: inherit;
}
.lp-faq-q :deep(svg) { color: var(--coral); transition: transform .3s ease; flex-shrink: 0; }
.lp-faq-item.open .lp-faq-q :deep(svg) { transform: rotate(45deg); }
.lp-faq-a { max-height: 0; overflow: hidden; transition: max-height .3s ease; }
.lp-faq-item.open .lp-faq-a { max-height: 420px; }
.lp-faq-a p { margin: 0; padding: 0 22px 20px; font-size: 13.5px; line-height: 1.8; color: var(--muted); }

/* ===== CTA ===== */
.lp-cta-wrap { padding-top: 20px; padding-bottom: 92px; }
.lp-cta {
  display: flex; align-items: center; justify-content: space-between; gap: 32px;
  padding: 48px 52px; border-radius: var(--r-lg); color: #fff;
  background: var(--ink);
  background-image: radial-gradient(circle at 92% -10%, rgba(238, 106, 75, .38), transparent 55%),
                    radial-gradient(circle at 0% 120%, rgba(29, 156, 138, .3), transparent 55%);
  box-shadow: var(--shadow-lg);
}
.lp-cta h2 { font-size: 28px; line-height: 1.4; letter-spacing: -.4px; margin: 0 0 10px; }
.lp-cta p { margin: 0; font-size: 14px; line-height: 1.8; color: rgba(255, 255, 255, .72); max-width: 620px; }

/* ===== 页脚 ===== */
.lp-footer { background: var(--ink); color: #fff; padding: 58px 0 26px; }
.lp-footer-top {
  display: flex; align-items: flex-start; justify-content: space-between; gap: 40px;
  padding-bottom: 32px; border-bottom: 1px solid rgba(255, 255, 255, .1);
}
.lp-footer-brand { display: flex; align-items: center; gap: 13px; }
.lp-footer-brand .lp-logo-mark { background: rgba(255, 255, 255, .1); }
.lp-footer-brand b { font-size: 16px; }
.lp-footer-brand p { margin: 3px 0 0; font-size: 12px; color: rgba(255, 255, 255, .5); }
.lp-footer-links { display: flex; flex-wrap: wrap; gap: 24px; }
.lp-footer-links a { color: rgba(255, 255, 255, .68); text-decoration: none; font-size: 13.5px; transition: color .2s ease; }
.lp-footer-links a:hover { color: #fff; }
.lp-footer-bottom {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding-top: 22px; font-size: 12.5px; color: rgba(255, 255, 255, .45);
}
.lp-top {
  display: inline-flex; align-items: center; gap: 4px; border: 0; background: transparent;
  color: rgba(255, 255, 255, .7); font-size: 12.5px; cursor: pointer; font-family: inherit;
}
.lp-top :deep(svg) { transform: rotate(-90deg); }
.lp-top:hover { color: #fff; }

.lp-backtop {
  position: fixed; right: 24px; bottom: 28px; z-index: 50; width: 44px; height: 44px;
  display: grid; place-items: center; border: 0; border-radius: 12px; cursor: pointer;
  background: var(--ink); color: #fff; box-shadow: var(--shadow-btn);
}
.lp-backtop :deep(svg) { transform: rotate(-90deg); }

.lp-fade-enter-active, .lp-fade-leave-active { transition: opacity .25s ease; }
.lp-fade-enter-from, .lp-fade-leave-to { opacity: 0; }

/* ===== 响应式 ===== */
@media (max-width: 960px) {
  .lp-menu, .lp-actions { display: none; }
  .lp-toggle { display: flex; }
  .lp-menu.open {
    display: flex; flex-direction: column; align-items: flex-start; gap: 14px;
    position: absolute; top: 100%; right: 20px; width: 240px; padding: 20px;
    background: #fff; border: 1px solid var(--line); border-radius: var(--r-md);
    box-shadow: var(--shadow);
  }
  .lp-toggle.open span:nth-child(1) { transform: translateY(8px) rotate(45deg); }
  .lp-toggle.open span:nth-child(2) { opacity: 0; }
  .lp-toggle.open span:nth-child(3) { transform: translateY(-8px) rotate(-45deg); }
  .lp-hero { padding: 138px 0 110px; }
  .lp-hero h1 { font-size: 38px; }
  .lp-grid-3 { grid-template-columns: repeat(2, 1fr); }
  .lp-about { grid-template-columns: 1fr; gap: 34px; }
  .lp-cta { flex-direction: column; align-items: flex-start; padding: 36px 30px; }
}

@media (max-width: 720px) {
  .lp-section { padding: 64px 0; }
  .lp-hero { padding: 120px 0 92px; }
  .lp-hero h1 { font-size: 30px; letter-spacing: -.4px; }
  .lp-hero-sub { font-size: 14.5px; }
  .lp-head h2, .lp-about-copy h2 { font-size: 25px; }
  .lp-grid-3 { grid-template-columns: 1fr; }
  .lp-footer-top { flex-direction: column; gap: 24px; }
  .lp-footer-links { gap: 16px; }
  .lp-footer-bottom { flex-direction: column; align-items: flex-start; }
  .lp-cta h2 { font-size: 22px; }
}
</style>
