"""教师端权限控制。

职责：定义教师工作台接口的角色鉴权（教师或管理员）。
关键接口/模型：IsTeacherRole
"""
from rest_framework.permissions import BasePermission


class IsTeacherRole(BasePermission):
    """教师或管理员可访问教师工作台接口。"""

    message = '需要教师权限'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_superuser:
            return True
        profile = getattr(user, 'profile', None)
        return bool(profile and profile.role in ('teacher', 'admin'))
