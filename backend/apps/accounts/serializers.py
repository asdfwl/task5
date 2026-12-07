"""账号模块序列化工具。

职责：把 User + Profile 组合成对外返回的用户信息字典。
关键接口/模型：serialize_user(user)
"""


def serialize_user(user):
    """序列化当前登录用户，返回账号、昵称、角色、等级与目标。"""
    profile = user.profile
    return {
        'id': user.pk,
        'account': user.username,
        'name': profile.name,
        'role': profile.role,
        'level': profile.level,
        'target': profile.target,
    }
