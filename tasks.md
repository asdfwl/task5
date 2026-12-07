# LinguaBridge 全功能测试 · Tasks

1. 后端修复
   - [x] F1 `apps/community/views.py`：posts 取最近 N 条后反转
   - [x] F2 `apps/courses/views.py`：课程讨论 1–500 字校验
   - [x] F4 `apps/dashboard/views.py`：coursesActive 仅计已开始课程
   - [x] F5 `apps/adminpanel/views.py`：分配教师回写默认 teacher_title
   - [x] F7 `apps/courses/serializers.py`：课程讨论取最近 20 条
   - [x] 更新 `API_CONTRACT.md`（F1/F2/F4/F5/F7）
2. 前端修复
   - [x] F2 `CourseDetailView.vue`：textarea maxlength + 字数提示
   - [x] F3 `VocabSessionView.vue`：中途返回提交已答结果
   - [x] F6 `ReportView.vue`：按钮文案
   - [x] `npm.cmd run build` 验证
3. 测试脚本（临时目录 `C:\Users\asdfwl\AppData\Local\Temp\lb_qa.py`）
   - [x] 认证 12 项
   - [x] 首页 4 项
   - [x] 课程 6 项（含讨论边界）
   - [x] 词汇 8 项（含 finish 联动）
   - [x] 口语 5 项
   - [x] 报告 4 项（含 next-plan 幂等）
   - [x] 社区 6 项（含 31 条最新可见）
   - [x] 权限 4 项（401/403）
   - [x] 后台 8 项
   - [x] 教师 4 项
   - [x] MQ 3 项（once / 重试 / failed）
   - [x] 结果：102/102 通过
4. 浏览器走查（browser_use，5173）
   - [x] 管理员登录跳转 / 四页签 / 教师下拉
   - [x] 教师登录跳转 / 学员列表 / 讨论区
   - [x] 学员首页 / 课程讨论可见教师回复 / 发讨论与字数计数
   - [x] 词汇会话中途退出（XP 12→22，已答 3）
   - [x] 口语页 6 句渲染 / 报告周期切换与「生成学习计划」
   - [x] 社区发帖与点赞切换
5. 清理与汇总
   - [x] 删除 QA 账号/帖子/计划/留言/MQ 测试数据
   - [x] 清理历史遗留测试账号（tester1/tester2/e2etest/proxy/test1/regtest/browser）与测试留言
   - [x] 恢复课程教师与职称、核对 demo 角色（student）
   - [x] 冒烟回归 11 项全部通过
