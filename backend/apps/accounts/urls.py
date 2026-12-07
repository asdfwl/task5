"""账号与鉴权路由。

职责：注册、邮箱验证码、找回密码、登录/登出与当前用户信息。
关键接口/模型：/api/auth/ 下的 register、email-code、password-code、password-reset、login、me、logout
"""
from django.urls import path

from .views import (
    LoginView,
    LogoutView,
    MeView,
    PasswordCodeView,
    PasswordResetView,
    RegisterView,
    SendEmailCodeView,
)

urlpatterns = [
    # 注册（校验邮箱验证码）
    path('register', RegisterView.as_view()),
    # 发送注册邮箱验证码
    path('email-code', SendEmailCodeView.as_view()),
    # 忘记密码：发送重置验证码
    path('password-code', PasswordCodeView.as_view()),
    # 忘记密码：校验验证码并重设密码
    path('password-reset', PasswordResetView.as_view()),
    # 登录，返回 token 与用户信息
    path('login', LoginView.as_view()),
    # 当前用户信息（GET 查询 / PATCH 修改资料）
    path('me', MeView.as_view()),
    # 登出（删除 token）
    path('logout', LogoutView.as_view()),
]
