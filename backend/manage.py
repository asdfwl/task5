#!/usr/bin/env python
"""Django 管理命令入口。

职责：设置默认 settings 模块并转发命令行参数给 Django 管理框架。
关键接口/模型：main()
用法示例：python manage.py runserver / migrate / seed 等
"""
import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
