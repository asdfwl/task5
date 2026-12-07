"""WSGI 入口配置。

职责：暴露 WSGI application 对象，供传统 WSGI 服务器（如 gunicorn）加载。
关键接口/模型：application
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
