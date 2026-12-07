#!/usr/bin/env bash
# Render 构建脚本：安装依赖 → 收集静态文件 → 迁移 → 初始化演示数据
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput
python manage.py migrate --noinput

# 演示数据（幂等种子命令，失败不阻塞部署）
python manage.py seed || true
python manage.py seed_exams || true
python manage.py seed_fullpapers || true
python manage.py seed_topic_match || true
python manage.py seed_speaking || true
python manage.py seed_community || true
python manage.py seed_teachers || true
