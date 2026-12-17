"""Django 全局配置文件。

职责：加载 .env、注册各业务 app、配置数据库、DRF 鉴权、邮件（QQ SMTP）与日志。
关键接口/模型：load_env_file()、INSTALLED_APPS、REST_FRAMEWORK、EMAIL_* 配置
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def load_env_file(path):
    """读取 backend/.env（KEY=VALUE），不覆盖已存在的环境变量。"""
    if not path.exists():
        return
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file(BASE_DIR / '.env')

SECRET_KEY = os.environ.get('SECRET_KEY', 'linguabridge-dev-secret-key')
# 生产环境通过 DEBUG=0 关闭调试；Render 上已设置
DEBUG = os.environ.get('DEBUG', '1') == '1'
# 允许所有主机，兼容 Render 分配的域名
ALLOWED_HOSTS = [h for h in os.environ.get('ALLOWED_HOSTS', '*').split(',') if h]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
    'apps.accounts',
    'apps.courses',
    'apps.vocab',
    'apps.dashboard',
    'apps.mq',
    'apps.speaking',
    'apps.community',
    'apps.report',
    'apps.adminpanel',
    'apps.teacher',
    'apps.exams',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # 静态文件服务（生产环境由 WhiteNoise 提供 admin 等静态资源）
    'whitenoise.middleware.WhiteNoiseMiddleware',
    # 跨域：前端部署在 Vercel，与后端不同源
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

# 前端构建产物目录：Django 直接托管 SPA（单域名访问整站）
FRONTEND_DIST = BASE_DIR.parent / 'frontend' / 'dist'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [FRONTEND_DIST],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

import dj_database_url

# 本地默认 SQLite；配置 DATABASE_URL 后自动切换到 PostgreSQL（Supabase / Render 均适用）
DATABASE_URL = os.environ.get('DATABASE_URL', '')
if DATABASE_URL:
    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=int(os.environ.get('DB_CONN_MAX_AGE', '600')),
            conn_health_checks=True,
        )
    }
    # Supabase 要求 SSL 连接：URL 里没带 ?sslmode=... 时兜底补上
    db_options = DATABASES['default'].setdefault('OPTIONS', {})
    db_options.setdefault('sslmode', os.environ.get('DB_SSLMODE', 'require'))

    # Supabase 事务模式连接池（端口 6543）不支持服务端预处理语句与长连接
    if str(DATABASES['default'].get('PORT') or '') == '6543':
        db_options['prepare_threshold'] = None
        DATABASES['default']['CONN_MAX_AGE'] = 0
        DISABLE_SERVER_SIDE_CURSORS = True
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}

# ---- 跨域配置 ----
# 演示环境允许所有来源（前端在 Vercel 域名下）；如需收紧可设 CORS_ALLOW_ALL=0
CORS_ALLOW_ALL_ORIGINS = os.environ.get('CORS_ALLOW_ALL', '1') == '1'
if not CORS_ALLOW_ALL_ORIGINS:
    CORS_ALLOWED_ORIGINS = [
        o for o in os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',') if o
    ]


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---- 邮件发送（QQ 邮箱 SMTP）----
# 在 backend/.env 配置 EMAIL_HOST_USER（QQ 邮箱地址）与 EMAIL_HOST_PASSWORD（QQ 邮箱 SMTP 授权码）
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.qq.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '465'))
EMAIL_USE_SSL = os.environ.get('EMAIL_USE_SSL', '1') == '1'
EMAIL_USE_TLS = False
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
EMAIL_TIMEOUT = int(os.environ.get('EMAIL_TIMEOUT', '15'))
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', '') or (
    f'LinguaBridge <{EMAIL_HOST_USER}>' if EMAIL_HOST_USER else 'LinguaBridge <no-reply@qq.com>'
)
EMAIL_DELIVERY_READY = bool(EMAIL_HOST_USER and EMAIL_HOST_PASSWORD)
EMAIL_BACKEND = (
    'django.core.mail.backends.smtp.EmailBackend'
    if EMAIL_DELIVERY_READY
    else 'django.core.mail.backends.console.EmailBackend'
)

# ---- 邮件 HTTPS API（Brevo）----
# PythonAnywhere 免费版封禁 SMTP 出站，线上必须走 HTTPS API。
# 在 backend/.env 配置 BREVO_API_KEY，且 BREVO_FROM_EMAIL（默认复用 EMAIL_HOST_USER）需在 Brevo 验证为发件人。
BREVO_API_KEY = os.environ.get('BREVO_API_KEY', '')
BREVO_FROM_EMAIL = os.environ.get('BREVO_FROM_EMAIL', '') or EMAIL_HOST_USER
BREVO_FROM_NAME = os.environ.get('BREVO_FROM_NAME', 'LinguaBridge')
USE_BREVO = bool(BREVO_API_KEY and BREVO_FROM_EMAIL)

# 线上无可用邮件通道时，把验证码直接回传前端显示（EMAIL_CODE_INLINE=1 开启）
EMAIL_CODE_INLINE = os.environ.get('EMAIL_CODE_INLINE', '0') == '1'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': 'INFO'},
}
