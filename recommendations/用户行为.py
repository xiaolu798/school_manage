import os, django, random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'schoolmanage.settings')
django.setup()

from recommendations.models import UserAction
from resources.models import Resource
from favorites.models import Favorite  # 对应你的 tb_favorites
from django.contrib.auth import get_user_model

User = get_user_model()


def smart_simulate():
    users = list(User.objects.all())
    resources = list(Resource.objects.all())

    print(f"🚀 开始为 {len(users)} 个用户生成符合逻辑的展示数据...")

    for user in users:
        # 每个用户随机挑选 10 个资源产生互动
        selected_res = random.sample(resources, k=15)

        for res in selected_res:
            # --- 场景化逻辑判断 ---

            # 1. 基础：所有资源都会产生 'view' (权重1)
            actions_to_create = [('view', 1)]

            # 2. 借用逻辑：只有 can_borrow=1 的资源（如书、无人机）才产生 'borrow'
            if res.can_borrow:
                # 50% 概率产生借用记录
                if random.random() > 0.5:
                    actions_to_create.append(('borrow', 5))

            # 3. 收藏逻辑：符合逻辑的收藏
            # 书籍(cat_id:1) 和 电子产品(cat_id:2) 容易被收藏
            # 公共设施(cat_id:3) 几乎没人收藏
            is_collectable = False
            if res.category_id in [1, 2] and random.random() > 0.4:
                is_collectable = True
            elif res.category_id == 3 and random.random() > 0.9:  # 操场礼堂极低概率被收藏
                is_collectable = True

            if is_collectable:
                actions_to_create.append(('collect', 3))
                # --- 同步到 tb_favorites 表，确保前端收藏页有数据 ---
                Favorite.objects.get_or_create(user=user, resource=res)

            # --- 写入 UserAction 表 ---
            for act_name, score in actions_to_create:
                UserAction.objects.update_or_create(
                    user=user,
                    resource=res,
                    action_type=act_name,
                    defaults={'score': score}
                )

    print("✅ 数据模拟完成！")
    print("💡 结果：'借用'仅限书籍/设备，'收藏'已同步至 tb_favorites。")


if __name__ == "__main__":
    smart_simulate()