from django.db import models
from django.conf import settings
from resources.models import Resource


class UserAction(models.Model):
    ACTION_TYPES = (
        ('view', '查看'),  # 权重 1
        ('collect', '收藏'),  # 权重 3
        ('borrow', '借阅'),  # 权重 5
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=10, choices=ACTION_TYPES)
    # 也可以直接存权重分数，方便计算
    score = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # 记录用户的每一次行为，或者通过逻辑更新 score
        verbose_name = "用户行为"
