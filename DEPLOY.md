# 部署指南（Supabase + Render + Vercel）

目标架构：**前端 Vue3 → Vercel｜后端 Django/DRF → Render｜数据库 → Supabase PostgreSQL**

> 为什么后端不放 Vercel：Django 依赖常驻 WSGI 进程、`migrate`、静态文件收集，Vercel 的函数运行时有 10s 超时、无持久文件系统、无部署后钩子，把整站塞进去会出现「登录慢、偶尔 500、迁移没地方跑」。前端纯静态，放 Vercel 是最优；后端放 Render（仓库自带 `render.yaml`，零配置）。

## 0. 先决条件

- Python 3.11+、Node 18+（本地验证用）
- Supabase / Render / Vercel 三个免费账号
- 一个可用的邮箱 SMTP 授权码（注册验证码用，QQ 邮箱：设置 → 账户 → 开启 SMTP）

## 1. 数据库：Supabase

1. supabase.com → New project，Region 选 `ap-southeast-1`（新加坡）或 `ap-northeast-1`（东京）；数据库密码记牢。
2. 右上角 **Connect** → 选 **Session pooler**，复制连接串，格式：

```
postgresql://postgres.<项目ref>:<密码>@aws-0-<region>.pooler.supabase.com:5432/postgres
```

3. 末尾追加 `?sslmode=require`：

```
postgresql://postgres.abcdefghijkl:mypwd@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require
```

要点：
- 用户名是 `postgres.<项目ref>`，**带点**；
- 域名必须是 `.pooler.supabase.com`，`db.<ref>.supabase.co` 只解析 IPv6，连不上；
- 密码含 `@ : / # ?` 必须 URL 编码，或改用纯字母数字；
- 端口用 **5432**（session 模式）。若用 6543（transaction 池），`settings.py` 会自动关闭预处理语句与长连接。

## 2. 建表与灌数据

在本地、`backend/` 目录下，临时用 Supabase 连接串执行一次：

```bash
cd backend
export DATABASE_URL="postgresql://postgres.<ref>:<pwd>@aws-0-<region>.pooler.supabase.com:5432/postgres?sslmode=require"

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate --noinput
python manage.py seed                 # 演示数据（以下命令均幂等）
python manage.py seed_exams
python manage.py seed_fullpapers
python manage.py seed_topic_match
python manage.py seed_speaking
python manage.py seed_community
python manage.py seed_teachers

python manage.py createsuperuser      # 若要从旧库搬数据则跳过这步
```

### 2.1 迁移旧 SQLite 数据（可选，要保留线上账号时）

```bash
# 在不设 DATABASE_URL 的情况下，从旧库导出
unset DATABASE_URL
python manage.py dumpdata --natural-foreign --natural-primary \
  -e contenttypes -e auth.Permission -e mq -e sessions \
  --indent 2 -o ../dump.json

# 切到 Supabase 后导入
export DATABASE_URL="..."
python manage.py loaddata ../dump.json

# 修复自增序列（必做，否则新建用户报 duplicate key）
python manage.py sqlsequencereset auth authtoken accounts courses vocab exams speaking community mq dashboard | python manage.py dbshell

rm -f ../dump.json    # 内含密码哈希与验证码，别留、别提交
```

校验基线（原 SQLite 数据）：`auth_user 6 / exams_question 70 / vocab_word 36 / community_post 16 / exams_paper 10 / courses_course 3`。

## 3. 后端：Render

1. Render → New → **Blueprint**，选 GitHub 仓库 `asdfwl/task5`，会自动读取 `render.yaml`。
2. 在 Environment 里加：

| Key | Value |
|---|---|
| `DATABASE_URL` | 第 1 步的 Supabase 连接串 |
| `SECRET_KEY` | 随机 50 位字符串（`python -c "import secrets;print(secrets.token_urlsafe(50))"`） |
| `EMAIL_HOST_USER` | 你的 QQ 邮箱 |
| `EMAIL_HOST_PASSWORD` | SMTP 授权码 |
| `CORS_ALLOW_ALL` | `0` |
| `CORS_ALLOWED_ORIGINS` | `https://<你的vercel域名>` |

3. 部署时 `build.sh` 会自动 `collectstatic`、`migrate`、跑全部 seed（失败不阻塞）。
4. 拿到后端域名，例如 `https://linguabridge-api.onrender.com`，访问 `/admin/login/` 验证。

## 4. 前端：Vercel

1. Vercel → Add New → Project → 导入同一仓库。
2. **Root Directory 选 `frontend`**，Framework 自动识别为 Vite，Build Command `npm run build`，Output `dist`。
3. Environment Variable：

| Key | Value |
|---|---|
| `VITE_API_BASE` | `https://linguabridge-api.onrender.com`（不带结尾斜杠） |

4. Deploy。`frontend/vercel.json` 已配好 SPA 回退（所有路径 → `index.html`），前端路由刷新不会 404。

> `VITE_API_BASE` 是**构建时**注入的：改完必须 Redeploy，否则页面仍打旧后端地址。

## 5. 验收清单

- [ ] `curl -i https://<backend>/api/courses/` → 401 + `WWW-Authenticate: Token`（说明 DB 已连通）
- [ ] `https://<backend>/admin/login/` 能登录，Table Editor 能看到 22 张表
- [ ] Vercel 首页能打开，注册 → 收邮件验证码 → 登录成功
- [ ] 课程 / 单词 / 口语 / 考试 / 社区 / 教师端 / 管理端逐个点一遍
- [ ] Supabase → Table Editor 里确认 `auth_user`、`vocab_wordprogress` 有新写入

## 6. 本地离线运行（答辩保命方案）

不设 `DATABASE_URL` 时自动回落 `backend/db.sqlite3`：

```bash
cd backend && python manage.py runserver 8000     # Django 同时托管 frontend/dist
# 或者前后端分离调试：
cd backend && python manage.py runserver 8000
cd frontend && npm install && npm run dev          # vite 代理 /api 到 8000
```

## 7. 常见故障

| 现象 | 原因 / 处理 |
|---|---|
| `could not translate host name` | 用了 `db.xxx.supabase.co`（IPv6），改用 `.pooler.supabase.com` |
| `password authentication failed` | 用户名少了 `.<项目ref>`，或密码没 URL 编码 |
| `duplicate key value violates unique constraint` | 没跑 `sqlsequencereset` |
| Render 首次访问很慢 | 免费版休眠，约 30–50s 冷启动；答辩前先访问一次热身 |
| Vercel 页面接口 404 / CORS | `CORS_ALLOWED_ORIGINS` 没写 Vercel 域名，或前端没 Redeploy |
| Supabase 全部请求 500 | 免费项目 7 天无活动被暂停，面板点 Restore |
| 邮件发不出去 | QQ 邮箱未开 SMTP，或用了登录密码而不是授权码 |
| `dbshell` 报 `psql` 未安装 | `manage.py dbshell` 依赖本机 psql 客户端。装 `postgresql-client`，或把 `sqlsequencereset` 输出的 SQL 直接贴到 Supabase 的 SQL Editor 执行 |

## 8. 环境变量总表

后端（`backend/.env` 或 Render Environment）：

```
SECRET_KEY / DEBUG / ALLOWED_HOSTS / DATABASE_URL
CORS_ALLOW_ALL / CORS_ALLOWED_ORIGINS
EMAIL_HOST / EMAIL_PORT / EMAIL_USE_SSL / EMAIL_HOST_USER / EMAIL_HOST_PASSWORD
```

前端（Vercel Environment）：

```
VITE_API_BASE
```

`.env` 已被 `.gitignore` 忽略；`.env.example` 是模板，可安全提交。
