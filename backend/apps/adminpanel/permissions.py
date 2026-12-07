"""管理端权限控制。

职责：定义管理端接口的角色鉴权类（管理员、管理员或学员）。
关键接口/模型：IsAdminRole、IsAdminOrStudent
"""
from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """仅管理员（Profile.role == 'admin'）或 Django 超级管理员可访问。"""

    message = '需要管理员权限'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_superuser:
            return True
        profile = getattr(user, 'profile', None)
        return bool(profile and profile.role == 'admin')


class IsAdminOrStudent(BasePermission):
    """管理员或学员可访问（用于词书管理等开放功能），教师不可。"""

    message = '需要管理员或学员权限'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_superuser:
            return True
        profile = getattr(user, 'profile', None)
        return bool(profile and profile.role in ('admin', 'student'))
