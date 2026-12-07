# LinguaBridge 全功能测试与遗漏完善 · Spec

## 1. 目标
对 LinguaBridge 现有全部功能（认证 / 首页 / 课程 / 词汇 / 口语 / 报告 / 社区 / MQ / 后台 / 教师工作台）做端到端测试，重点覆盖跨功能联动的小需求，并修复审计中发现的遗漏。

## 2. 已完成的审计结论（基于现有代码）
- 后端路由完整：`config/urls.py` 已挂载 accounts/courses/vocab/dashboard/mq/speaking/community/report/adminpanel/teacher。
- 契约 v1–v4 与实际模型/序列化基本一致；教师工作台已通过实测。
- 发现以下遗漏/缺陷（本次修复范围）：

| 编号 | 位置 | 问题 | 影响 |
|---|---|---|---|
| F1 | `backend/apps/community/views.py` `PostListCreateView.get` | 先正序取前 `limit` 条，帖子超过 30 条后最新帖子不可见，刷新后刚发的帖子消失 | 社区发帖→列表联动断裂 |
| F2 | `backend/apps/courses/views.py` `DiscussionView` | 课程讨论无 1–500 字上限（社区/教师端均有），前端 textarea 也无 maxlength | 契约外输入可写入超长内容 |
| F3 | `frontend/src/views/VocabSessionView.vue` | 只在答完最后一词时提交；中途点「返回词书」直接离开，已答结果丢失（不写 DayRecord/XP/MQ） | 词汇学习→首页统计、报告联动缺失 |
| F4 | `backend/apps/dashboard/views.py` `DashboardView` | `coursesActive` 统计所有 Enrollment，点「关注」就会 +1，不是真正在学课程 | 首页统计失真 |
| F5 | `backend/apps/adminpanel/views.py` `CourseTeacherView.patch` | 课程被清空教师后重新分配时 `teacher_title` 仍为空，课程详情显示空职称 | 后台分配→课程详情联动不完整 |
| F6 | `frontend/src/views/ReportView.vue` | 按钮写「生成下周计划」，实际生成的是首页「今日学习计划」 | 文案与行为不一致 |
| F7 | `backend/apps/courses/serializers.py` `serialize_course_detail` | 讨论区取最早 20 条，超过 20 条后新讨论（含教师回复）学员看不到 | 教师回复→学员讨论区联动断裂 |

## 3. 修复方案（决策完成）

### F1 社区最新 N 条
- 文件：`backend/apps/community/views.py`
- 函数：`PostListCreateView.get`
- 改法：先按 `('-created_at', '-id')` 取 `limit` 条，再反转返回，保持响应时间正序。
- 契约：`API_CONTRACT.md` 社区 posts 行补充「取最近 N 条后按时间正序」。

### F2 课程讨论长度校验
- 文件：`backend/apps/courses/views.py` `DiscussionView.post`
  - 空文本继续 400；新增 `len(text) > 500 → error('留言内容不能超过 500 字')`。
- 文件：`frontend/src/views/CourseDetailView.vue` 讨论 textarea
  - 增加 `maxlength="500"`，并在发布按钮旁显示 `{{ msg.length }} / 500`。
- 契约：courses discussion 行注明 1–500 字。

### F3 词汇会话中途退出保留结果
- 文件：`frontend/src/views/VocabSessionView.vue`
- 新增 `async function leaveSession()`：若 `results.length > 0 && !summary.value`，先调用 `post('/vocab/session/finish', {mode, seconds, results})` 提交已答部分（失败不阻塞返回），再 `router.push('/app/vocab')`。
- `session-back` 按钮改调 `leaveSession`；结算页「返回词书」仍直接返回（已提交）。
- 不新增后端接口；复用现有幂等 finish 逻辑。

### F4 首页「在学课程」口径
- 文件：`backend/apps/dashboard/views.py` `DashboardView.get`
- 改法：`coursesActive` 改为 `Enrollment.objects.filter(user=user).exclude(completed_lessons=[]).count()`（关注但未完成任何课时不计入）。
- 契约：dashboard `stats.coursesActive` 说明「已开始学习（至少完成 1 课时）的课程数」。

### F5 分配教师职称回写
- 文件：`backend/apps/adminpanel/views.py` `CourseTeacherView.patch`
- 改法：分配教师时若 `course.teacher_title` 为空，则写默认值 `'主讲教师'`，并纳入 `update_fields`。
- 契约：管理员课程分配行补充「teacher_title 为空时回写默认值」。

### F6 报告按钮文案
- 文件：`frontend/src/views/ReportView.vue`
- 「生成下周计划」→「生成学习计划」；生成成功提示保持「已生成 N 条今日计划」。

### F7 课程讨论最近 20 条
- 文件：`backend/apps/courses/serializers.py` `serialize_course_detail`
- 改法：按 `('-created_at','-id')` 取 20 条后反转为时间正序。
- 契约：courses 详情 discussion 注明「最近 20 条（旧→新）」。

## 4. 测试矩阵（脚本放临时目录，不提交项目）
使用 Python `urllib` + 断言，针对 `http://127.0.0.1:8000`：

1. 认证：email-code 正常/非法邮箱/60s 冷却；register 成功/弱密码/错验证码/重复邮箱；login 正确/错误；me；logout 后 401。
2. 首页：GET dashboard 字段齐全；新增/切换计划；跨用户隔离。
3. 课程：列表/详情/关注切换/课时完成幂等 + 进度/完成数；课程不存在 404；讨论空文本 400、501 字 400、正常发布。
4. 词汇：books/words/state；PUT 非法 dailyGoal、不存在词书；session learn/review；finish 计 XP、DayRecord、MQ；首页 wordsLearned 联动。
5. 口语：sentences/state；attempt ASR 打分、自评、缺 selfScore 400、超范围 400；state 联动。
6. 报告：week/month 结构、weakPoints 3 项、next-plan 生成任务并在 dashboard 可见、重复生成不重复创建。
7. 社区：groups、join 切换、posts 最新 30（造 31 条验证）、发帖空/501、like 切换、后台删除后消失。
8. 权限：匿名 401、学员访问 admin/teacher 403、教师访问 admin 403。
9. 后台：overview/users 搜索与角色过滤/改角色/停用/不能改自己/分配教师/教师列表/删帖。
10. 教师：overview、课程详情（本课程/非本人课程 404）、发留言→学员课程讨论可见。
11. MQ：`mqworker --once` 处理 pending；投递未知 topic 验证 3 次重试后 failed；overview.mq 计数一致。
12. 前端：`npm.cmd run build` 通过；浏览器走查登录/首页/课程完成课时/词汇会话中途退出/口语自评/报告生成计划/社区发帖点赞/后台四页签/教师工作台。

## 5. 数据清理
- 测试脚本使用独立临时账号（如 `qa_*@example.com`），结束时删除该用户及其关联数据、测试帖子、测试计划、测试 MQ 任务。
- 保留 seed 数据与 demo/admin/教师账号原有状态（test 后核对 demo 仍为 student）。

## 6. 交付
- 修复上述 F1–F6，更新 `API_CONTRACT.md`。
- 输出测试结果汇总：通过项、修复项、仍存在的已知限制。
