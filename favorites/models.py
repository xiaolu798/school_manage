from django.db import models
from django.conf import settings
from resources.models import Resource  # 导入资源模型


class Favorite(models.Model):
    # 使用 settings.AUTH_USER_MODEL 引用自定义 User 更加健壮
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='my_favorites',
        verbose_name="用户"
    )
    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        related_name='favorited_users',
        verbose_name="资源"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="收藏时间")

    class Meta:
        db_table = 'tb_favorites'  # 保持表名规范
        unique_together = ('user', 'resource')  # 防止重复收藏
        verbose_name = "收藏管理"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} 收藏了 {self.resource.name}"
