"""ASGI 入口配置。

职责：暴露 ASGI application 对象，供支持异步的服务器（如 daphne/uvicorn）加载。
关键接口/模型：application
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()
