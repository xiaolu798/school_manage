import os
import django
import random

# 1. 环境初始化
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "schoolmanage.settings")
django.setup()

from django.contrib.auth import get_user_model
from resources.models import Resource
from comments.models import Comment

User = get_user_model()


def create_precise_comments():
    # 获取之前创建的 10 个测试用户
    users = list(User.objects.filter(username__startswith="user_"))
    # 获取数据库中所有的 26 个资源
    all_resources = Resource.objects.all()

    if not users or not all_resources.exists():
        print("❌ 错误：请先确保 10 个账号已创建，且资源表 tb_resources 中有数据！")
        return

    # 分类话术库
    templates = {
        "math": ["张宇老师这题绝了，1000题确实比660难。", "线性代数还是得看这个讲义，清晰！", "数学考研党集合！"],
        "law": ["罗翔老师说，法益是刑法的核心。", "法学1确实是基础，看这个视频复习很有用。", "刑法学教程有配套课件吗？"],
        "computer": ["计算机简史必看，对理解底层逻辑很有帮助。", "求计算机信息技术课件的 PPT 原件！", "Mac 下跑这个环境有点费劲啊。"],
        "campus": ["篮球场现在人多吗？", "阅览室空调开得太足了，记得带外套。", "操场跑道修好了没？"],
        "default": ["这个资源找了好久，谢谢分享！", "收藏了，期末考试就靠它了。", "打卡学习！"]
    }

    print(f"🚀 正在为 {all_resources.count()} 个资源生成精准评论...")

    for res in all_resources:
        # --- 根据资源名称（name列）自动匹配评论池 ---
        res_name = res.name
        if "数学" in res_name or "线性代数" in res_name:
            pool = templates["math"]
        elif "刑法" in res_name or "法学" in res_name:
            pool = templates["law"]
        elif "计算机" in res_name or "Mac" in res_name or "机房" in res_name:
            pool = templates["computer"]
        elif any(k in res_name for k in ["场", "室", "礼堂", "教室"]):
            pool = templates["campus"]
        else:
            pool = templates["default"]

        # 每个资源随机生成 1-3 条主评论
        for _ in range(random.randint(1, 3)):
            user = random.choice(users)
            content = random.choice(pool)

            root = Comment.objects.create(
                user=user,
                resource=res,
                content=content,
                parent=None
            )

            # 40% 概率产生回复（测试盖楼效果）
            if random.random() > 0.6:
                reply_user = random.choice(users)
                Comment.objects.create(
                    user=reply_user,
                    resource=res,
                    content=f"我觉得你说得对，@{user.username} 也是这么想的。",
                    parent=root
                )

    print("\n✨ 数据对齐完成！现在打开前端，每个资源详情页下面都有评论了。")


if __name__ == "__main__":
    create_precise_comments()