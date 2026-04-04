from django.db import models
from django.conf import settings
from resources.models import Resource  # 假设你的资源模型在这里


class Comment(models.Model):
    # 关联用户：使用自定义用户模型配置
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    # 关联资源：评论所属的视频/课件
    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    # 评论内容
    content = models.TextField()

    # B站风格：父子结构（盖楼）
    # parent 为空代表是顶层评论，不为空代表是回复某人的评论
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='replies'
    )

    # 时间排序：按次序来
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tb_comment'
        # 默认按时间升序排列，即先发的在上面（次序模式）
        ordering = ['created_at']
