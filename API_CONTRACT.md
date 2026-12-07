# LinguaBridge 前后端 API 契约（v1）

- 后端：Django 5 + DRF + SQLite，监听 `http://127.0.0.1:8000`
- 前端：Vue 3 + Vite，dev 端口 5173，通过 vite proxy 把 `/api` 转发到 8000（无需 CORS）
- 认证：`Authorization: Token <key>`（DRF authtoken）。未认证返回 401 `{"detail":"..."}`
- 错误格式：`{"detail": "人类可读中文错误"}`，状态码语义化（400/401/403/404）
- 所有字段命名：JSON 用 camelCase，后端内部 snake_case 由序列化层转换

## Auth
| 方法 | 路径 | 请求体 | 响应 |
|---|---|---|---|
| POST | /api/auth/email-code | `{email}` | `{sent, expiresIn:600, devCode?}`；仅接受 QQ 邮箱 |
| POST | /api/auth/password-code | `{email}` | `{sent, expiresIn:600, devCode?}`；邮箱须已注册 |
| POST | /api/auth/password-reset | `{email, code, password}` | `{reset:true}`；校验验证码后重设密码并注销旧 token |
| POST | /api/auth/register | `{email, code, password, name, level, target}` | `{token, user}` |
| POST | /api/auth/login | `{account, password}` | `{token, user}` |
| GET | /api/auth/me | — | `{user}` |
| POST | /api/auth/logout | — | 204 |

`user = {id, account, name, role: "student"|"teacher"|"admin", level, target}`
`account` 即登录名，新注册用户为邮箱；历史账号（如 demo）仍可用原用户名登录。

注册规则：邮箱必须为 QQ 邮箱（`@qq.com`，不区分大小写）且未注册；`code` 为 6 位、10 分钟内有效、一次性；
password ≥ 8 位且同时包含字母与数字；name 1–16 字；
level ∈ A1/A2/B1/B2/C1；target ∈ IELTS/TOEFL/CET-4/CET-6/考研英语/BEC/日常口语/职场英语。
`/auth/email-code` 同一邮箱 60 秒内不可重复获取；非 QQ 邮箱返回 400「注册需使用 QQ 邮箱（@qq.com）」；
验证码写入后投递 MQ `email.verification`，开发环境（DEBUG=True）响应额外返回 `devCode` 便于联调。
注册成功投递 MQ `user.registered` `{userId, account, name}`。

忘记密码：`/auth/password-code` 复用 `EmailCode(purpose='reset')`，仅对已注册邮箱发送（60 秒冷却）；
`/auth/password-reset` 校验 6 位验证码（一次性、10 分钟有效）与密码规则后重设密码，
并删除该用户全部 authtoken（原登录态立即失效）。前端入口为登录页「忘记密码？」→ `/forgot-password`。

## Dashboard（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/dashboard/ | `{streak, today:{minutes,words,answered,correct}, plan:[{id,title,meta,done}], week:[{label:"一".."日", minutes}], stats:{wordsLearned, coursesActive, xp}}`；
`coursesActive` 为已开始学习（至少完成 1 课时）的课程数，仅关注不计入。 |
| POST | /api/dashboard/plan | body `{title, meta}` → task |
| POST | /api/dashboard/plan/{id}/toggle | → task |

## Courses（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/courses/ | `[{slug,title,badge,cover:"c1"|"c2"|"c3",lessons,weeks,desc,progress:0-100,status:"learning"|"new"}]` |
| GET | /api/courses/{slug} | `{slug,title,badge,cover,tags:[],rating,desc,facts:{lessons,units,hours,learners},teacher:{name,title},units:[{title,lessons:[{id,title,len,summary,audio,completed}]}],progress,followed,discussion:[{name,text,time}]}`；discussion 为最近 20 条（旧→新） |
| POST | /api/courses/{slug}/follow | 切换关注 → `{followed}` |
| POST | /api/courses/{slug}/lessons/{lessonId}/complete | 幂等 → `{progress, completedCount}`，完成后投递 MQ `course.lesson_completed` `{userId, slug, lessonId}` |
| POST | /api/courses/{slug}/discussion | body `{text}`（1–500 字）→ `{name,text,time}` |

种子课程：`ielts-listening`（c1, IELTS·B2–C1, 48 节）、`biz-speaking`（c2, SPEAKING·B1–B2, 40 节）、`cet4-sprint`（c3, CET-4·A2–B1, 60 节）。

## Vocab（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/vocab/books | `[{id,name,en,tag,tone,desc,total,learned}]` |
| GET | /api/vocab/books/{id}/words | `[{id,word,ipa,pos,meaning,en,example,cn,mnemonic,colloc:[],scene,tone,status}]`（`status` 为 new/learning/known，按当前登录用户返回） |
| GET | /api/vocab/state | `{bookId,dailyGoal,xp,today:{answered,correct,learned,reviewed,seconds},notebook:[wordId...]}` |
| PUT | /api/vocab/state | body `{bookId?, dailyGoal?}` → 更新后的 state |
| GET | /api/vocab/session?mode=learn\|review | 服务端选词：learn=该书未学词（至多 dailyGoal 个）；review=到期复习词 → `[word...]` |
| POST | /api/vocab/session/finish | body `{mode, seconds, results:[{wordId, known:boolean}]}` → `{xpGained, xp, today, words:[{wordId,status}]}`，投递 MQ `vocab.session_done` `{userId, mode, total, correct}` |

种子词书：`cet4`（四级核心，已扩充至 2424 词）、`ielts`（雅思高频 12 词）、`daily`（日常口语 12 词），原始种子词条见原文件 4843–4898 行。

## MQ 可观测（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/mq/tasks?limit=20 | 最近的任务 `[{id,topic,status,payload,result,retries,createdAt,finishedAt}]` |

MQ 实现：SQLite 表 `mq_task`（topic/payload/status/run_after/retries/result），
生产者 `mq.services.enqueue(topic, payload, delay=0)`；
消费者 `python manage.py mqworker [--once] [--interval 1]`，handler 注册装饰器 `@mq.registry.register("topic")`。
内置 handler：`user.registered`（模拟欢迎邮件，写日志）、`vocab.session_done`、`course.lesson_completed`（均更新统计并写结果）。

---

# v2 扩展：口语跟读 / 学习报告 / 学习小组

## Speaking 口语跟读（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/speaking/sentences | `[{id,text,cn,focus,tip,level,duration}]` focus 如「连读」「句尾降调」 |
| GET | /api/speaking/state | `{totalAttempts,avgScore,bestScore,today:{attempts,avgScore},recent:[attempt]}` |
| POST | /api/speaking/attempts | body `{sentenceId, transcript, seconds, selfScore?}` → `{attempt, stats}` |

`attempt = {id,sentenceId,text,score,transcript,seconds,source:"asr"|"self",feedback:[{type:"ok"|"warn",text}],createdAt}`

评分规则（服务端）：`transcript` 非空时用 `difflib.SequenceMatcher` 对归一化小写词序列求相似度，
`score = round(similarity*80 + 语速系数 20)`（语速 = 词数/秒，落在 1.2–3.0 得满分，超出线性衰减）；
`transcript` 为空时必须提供 `selfScore`(0-100)，`source="self"`，否则 400。
`feedback` 根据相似度与语速生成 2–3 条中文提示。
成功后 enqueue `speaking.attempt_done` `{userId, sentenceId, score}`。

种子 6 句（`python manage.py seed_speaking`，幂等）。

## Report 学习报告（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/report/?period=week\|month | 见下 |
| POST | /api/report/next-plan | 按薄弱项生成 3 条 PlanTask → `{created:[task], weakPoints}` |

响应：
```
{period,startDate,endDate,
 summary:{minutes,wordsLearned,wordsReviewed,accuracy,lessonsCompleted,speakingAttempts,speakingAvg,xp},
 week:[{label,minutes,words}],            // period=week 时 7 项；month 时按周聚合 4-5 项，label "第1周"…
 heatmap:[{date,level:0-4,minutes}],      // 最近 28 天
 dimensions:[{key,label,score}],          // 6 项：listening/speaking/vocabulary/reading/writing/exam
 weakPoints:[{title,why,action,score}],
 courses:[{slug,title,progress}],
 vocab:{learned,total},
 speaking:{attempts,avgScore}}
```
dimension 计算（写注释说明）：listening=课程平均进度×0.7+连续天数系数；speaking=口语平均分；
vocabulary=已学词占比×0.6+正确率×0.4；reading=已学词占比×0.5+课程进度×0.5；writing=课程进度×0.6；
exam=前五项均值。全部 clamp 0-100。
weakPoints 取 dimensions 最低 3 项，配固定中文 why/action 文案。

## Community 学习小组（需登录）
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/community/groups | `[{id,name,en,desc,tone,members,posts,joined,latest:{name,text,time}}]` |
| POST | /api/community/groups/{id}/join | 切换加入 → `{joined,members}` |
| GET | /api/community/groups/{id}/posts?limit=30 | `[{id,name,text,time,likes,liked,mine}]` 取最近 limit 条后按时间正序 |
| POST | /api/community/groups/{id}/posts | body `{text}`(1-500 字) → post，enqueue `community.post_created` |
| POST | /api/community/posts/{id}/like | 切换点赞 → `{likes,liked}` |

种子 3 个小组（`python manage.py seed_community`，幂等）：
`ielts-6.5` 雅思 6.5 冲刺 / `daily-reading` 每日精读 / `speaking-lab` 口语实验室，
每组 4 条种子留言（作者用已有 demo 学员与种子用户名，时间错开）。

新增 MQ handler：`speaking.attempt_done`、`community.post_created`、`report.plan_generated`，均为写日志 + 返回摘要字符串。

---

# v3 扩展：后台管理（仅管理员）

权限：`Profile.role == 'admin'` 或 Django 超级管理员；其他用户访问返回 403，未登录 401。

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/admin/overview | 运营概览：`{users:{total,students,teachers,admins,new7d,active7d}, learning:{enrollments,lessonsCompleted,wordsLearned,speakingAttempts,avgScore}, content:{courses,lessons,books,words,groups,posts}, mq:{pending,failed,doneToday}, signupTrend:[{date,count}×7], recentUsers:[{id,account,name,role,dateJoined}]}` |
| GET | /api/admin/users?q=&role= | 用户列表（最多 60），含 `learnedWords`、`enrollments`、`active`、`lastLogin` |
| PATCH | /api/admin/users/{id} | `{role?: "student"\|"teacher", active?: bool}`；不能修改自己或超级管理员 |
| GET | /api/admin/courses | `[{slug,title,badge,teacher,teacherId,teacherAccount,lessons,learners,enrollments,avgProgress}]` |
| PATCH | /api/admin/courses/{slug} | `{teacherId?: int\|null}` 分配授课教师（置空则取消），回写 `teacher_name`；`teacher_title` 为空时补默认「主讲教师」 |
| GET | /api/admin/teachers | 可分配的教师/管理员账号 `[{id,account,name,role,courses}]` |
| GET | /api/admin/posts | 最近 30 条社区留言 |
| DELETE | /api/admin/posts/{id} | 删除留言，返回 204 |

前端：`/app/admin`（`meta.role='admin'` 路由守卫）；侧边栏与用户菜单仅对管理员显示「后台管理」；
管理员登录成功后直接跳转 `/app/admin`，学员手动访问会被重定向回学习首页。
登录/注册接口会更新 `last_login`，用于「最近登录」与近 7 天活跃统计。

---

# v4 扩展：教师工作台（教师 / 管理员）

权限：`Profile.role ∈ ('teacher','admin')` 或 Django 超级管理员；学员 403，未登录 401。
课程归属：`Course.teacher` 外键（`SET_NULL`），只有被分配的教师能看到该课程的学员与讨论；
管理员可查看全部课程。

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/teacher/overview | `{summary:{courses,students,avgProgress,lessonsCompleted,newMessages}, courses:[{slug,title,badge,cover,desc,lessons,students,enrollments,avgProgress,lessonsCompleted,messages}], recentMessages:[{course,courseTitle,name,text,time}]}`；`newMessages` 为近 7 天讨论数 |
| GET | /api/teacher/courses/{slug} | `{course, students:[{id,name,account,level,target,progress,completedLessons,lastLogin}], messages:[{name,text,time,role,mine}]}`；非本人课程 404 |
| POST | /api/teacher/courses/{slug}/messages | body `{text}`(1-500 字) → 以教师身份创建讨论留言，返回 `{name,text,time,role:"teacher",mine:true}` |

种子教师账号（`python manage.py seed_teachers`，幂等，密码统一 `teach1234`）：

| 账号 | 姓名 | 课程 |
|---|---|---|
| zhouyining | 周以宁 | ielts-listening |
| linyizhou | 林一舟 | biz-speaking |
| chenzhiyao | 陈知遥 | cet4-sprint |

前端：`/app/teacher`（`meta.role=['teacher','admin']` 路由守卫）；侧边栏「教学 · 教师工作台」与用户菜单入口
仅对教师/管理员显示；教师登录成功后直接跳转 `/app/teacher`。
管理员可在「后台管理 · 课程管理」的「授课教师」下拉中分配/清空课程归属。

---

# v5 扩展：QQ 注册 / 忘记密码 / 管理员重置密码 / 词书导入

## 账号安全

| 方法 | 路径 | 请求体 | 说明 |
|---|---|---|---|
| POST | /api/auth/email-code | `{email}` | 仅 `@qq.com` 邮箱；已注册邮箱返回 400 |
| POST | /api/auth/register | `{email, code, password, name, level, target}` | 服务端再次校验 QQ 域名 |
| POST | /api/auth/password-code | `{email}` | 忘记密码：仅已注册邮箱，60 秒冷却 |
| POST | /api/auth/password-reset | `{email, code, password}` | 验证码一次性；成功后删除该用户所有 Token |
| POST | /api/admin/users/{id}/reset-password | `{}` | 管理员生成 10 位随机临时密码（7 字母 + 3 数字）并返回一次；禁止重置自己或超级管理员；同时删除目标用户全部 Token |

前端：登录页密码行右侧「忘记密码？」→ `/forgot-password`（AuthView `mode='forgot'`）；
注册页邮箱输入框限制为 `@qq.com` 并在前端先行提示；后台用户表新增「重置密码」按钮与临时密码弹窗。

## 词书管理（仅管理员）

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/admin/books | `[{id,name,en,tag,tone,desc,order,words}]`，按 `order,id` 排序，`words` 为词条数 |
| POST | /api/admin/books/import | 导入 JSON，成功 201 `{book, created}` |
| POST | /api/admin/books/{bookId}/words/import | 向已有词书追加词条，成功 201 `{book, added, skipped}` |

导入请求体：

```json
{
  "id": "可选，2-32 位小写字母/数字/短横线，缺省自动生成 book-xxxxxx",
  "name": "必填，≤32 字",
  "en": "可选，≤64", "tag": "可选，≤64",
  "tone": "可选，teal|lime|violet|amber|sky|rose，非法值回退 teal",
  "desc": "可选",
  "words": [
    {"id": "可选，缺省 {bookId}-w001", "word": "必填，≤64", "meaning": "必填，≤128",
     "ipa": "≤64", "pos": "≤32", "en": "≤128", "example": "", "cn": "", "mnemonic": "",
     "colloc": ["短语1", "短语2"], "scene": "≤32", "tone": "≤16"}
  ]
}
```

校验：`words` 1–500 条；单词/释义必填；词书 ID 与词条 ID 全局唯一（重复返回 400）；
任何校验失败都不会写入数据，创建过程使用 `transaction.atomic`；新词书 `order` 取现有最大值 +1。
前端：`/app/admin` 新增「词书管理」页签，支持上传 `.json` 与 `.csv`（CSV 首行表头需含 `word,meaning`，
可选 `ipa,pos,en,example,cn,mnemonic,colloc,scene`），预览词条数量后点击导入。
导入后的词书立即可在学员 `/app/vocab` 词书列表中选择。

追加词条（`POST /api/admin/books/{bookId}/words/import`）：
- 请求体 `{words:[...]}`，字段与导入一致，单次 1–500 条；词书不存在返回 404。
- 按单词（忽略大小写）在目标词书内去重，重复词条计入 `skipped` 而不报错。
- 缺省词条 ID 自动续接 `{bookId}-wNNN`，显式 ID 需全局唯一（冲突返回 400）。
- 前端「词书管理」页签新增「向已有词书追加词条」区域，可选择目标词书并上传 JSON/CSV。
- 当前 `cet4` 词书已追加四级词库 2412 个词条（来源 DenoPark CET-4 词表，去重后 2424 条）。

## v5.1 词书详情页

- 路由：`/app/vocab/books/:bookId`，由学员词书页点击卡片进入。
- 页面展示词书全部词条，支持关键词搜索与 new/learning/known 状态筛选；列表按每页 50 条分页展示。
- 点击任意词条打开详情弹窗，查看音标、词性、释义、例句、记忆提示与搭配。
- 弹窗内可直接记录「认识 / 还不熟」，复用 `POST /api/vocab/session/finish`（单条 `results`），
  状态、今日进度、XP 与词书封面进度同步更新；同一词条在本页面重复操作只记录一次。
- 「开始学习这本」会调用 `PUT /api/vocab/state` 切换当前词书，再进入闪卡学习。

## 真实邮件投递（QQ SMTP）

在 `backend/.env` 配置（已被 settings 自动加载，不进入版本库）：

```env
EMAIL_HOST=smtp.qq.com
EMAIL_PORT=465
EMAIL_USE_SSL=1
EMAIL_HOST_USER=你的QQ邮箱@qq.com
EMAIL_HOST_PASSWORD=16位SMTP授权码
DEFAULT_FROM_EMAIL=LinguaBridge <你的QQ邮箱@qq.com>
```

- 配置齐全时 `EMAIL_DELIVERY_READY=True`，验证码任务 `email.verification` 由 MQ 消费者通过 QQ SMTP 真实发送，
  API 响应不再返回 `devCode`；未配置时回退 console backend，仅在 DEBUG 下返回 `devCode` 供联调。
- 需保持 `python manage.py mqworker` 常驻运行，否则验证码任务会停留在 pending；失败重试 3 次后标记 failed。
- 发送失败原因可在 `MQTask.result` 查看（如 535 授权码错误、连接超时）。
