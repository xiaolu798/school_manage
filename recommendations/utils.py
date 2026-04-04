from recommendations.models import UserAction


def record_user_action(user, resource, action_type):
    # 1. 基础安全检查
    if not user or not user.is_authenticated:
        return

    # 2. 定义行为对应的分值
    weights = {
        'view': 1,  # 查看
        'collect': 3,  # 收藏
        'borrow': 5  # 借用
    }
    s = weights.get(action_type, 1)

    # 3. 执行更新或创建
    # 注意：这里的 defaults 里的键名必须是你 models.py 里定义的字段名
    UserAction.objects.update_or_create(
        user=user,
        resource=resource,
        action_type=action_type,
        defaults={'score': s}
    )
