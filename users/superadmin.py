import os
import django
import random

# 1. 环境初始化
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "schoolmanage.settings")
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()
# 创建超级管理员，同时补全所有必填字段
admin_user = User.objects.create_superuser(
    username="superadmin",
    email="admin@school.edu.cn",
    password="password123",
    role="admin",         # 核心：标记为管理员角色
    college="管理部门",    # 填充非空字段
    major="系统管理",      # 填充默认值
    contact="0556-1234"
)
admin_user.save()
print("独立后台管理员账号创建成功！")