import os
import django
import random

# 1. 环境初始化
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "schoolmanage.settings")
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()


def create_diverse_test_accounts():
    print("🚀 开始创建 10 个多样化的测试账号...")

    # 定义学院和专业的池子，用于随机分配
    colleges = ["信息工程学院", "经管学院", "外国语学院", "艺术学院", "机械工程学院"]
    majors = ["计算机科学", "金融学", "商务英语", "视觉传达", "自动化", "软件工程", "大数据"]

    # 定义角色分配：第1个是老师，其余是学生
    roles = ['teacher'] + ['student'] * 9

    for i in range(1, 11):
        username = f"user_{i}"
        email = f"test{i}@example.com"
        current_role = roles[i - 1]

        # 随机选择一个学院
        user_college = random.choice(colleges)

        # --- 核心逻辑：角色判断 ---
        if current_role == 'teacher':
            user_major = None  # 教师不设专业
        else:
            user_major = random.choice(majors)  # 学生随机分配专业

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': username,
                'role': current_role,
                'college': user_college,
                'major': user_major,
                'status': 'active',
            }
        )

        if created:
            user.set_password("password123")
            user.save()
            major_display = user_major if user_major else "（无）"
            print(f"✅ 成功: {username} | 角色: {current_role:7} | 学院: {user_college:6} | 专业: {major_display}")
        else:
            # 如果账号已存在，我们更新一下它的学院和专业，确保测试数据是最新的
            user.college = user_college
            user.major = user_major
            user.save()
            print(f"🟡 更新: {email} 的学院和专业信息")

    print("\n✨ 10 个多样化账号创建/更新完成！")


if __name__ == "__main__":
    create_diverse_test_accounts()