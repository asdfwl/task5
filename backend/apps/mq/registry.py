"""MQ 处理器注册表。

职责：维护 topic -> handler 的映射，提供 @register 装饰器。
关键接口/模型：HANDLERS、register(topic)
"""

HANDLERS = {}


def register(topic):
    """装饰器：把函数注册为指定 topic 的消息处理器。"""
    def decorator(func):
        HANDLERS[topic] = func
        return func
    return decorator
