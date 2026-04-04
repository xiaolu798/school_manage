from django.db import models
from django.conf import settings


class Notification(models.Model):
    CATEGORY_CHOICES = (
        # 社交类
        ('comment', '评论通知'),  # 有人评论了你的资源
        ('reply', '回复通知'),  # 有人回复了你的评论
        # 业务类
        ('borrow', '借阅成功'),  # 申请借用被同意
        ('remind', '还书提醒'),  # 借阅即将到期
        ('return', '还书成功'),  # 管理员确认收到还书
        # 系统类
        ('audit', '审核通知'),  # 上传资源的审核结果
        ('system', '系统公告'),  # 全体广播
    )

    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name="接收者"
    )

    # 新增：发送者（谁触发了通知）
    # 如果是系统自动发送或还书提醒，可以为 Null
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_notifications',
        null=True,
        blank=True,
        verbose_name="发送者"
    )

    title = models.CharField(max_length=150, verbose_name="标题")
    content = models.TextField(verbose_name="内容")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='comment')

    # 关联业务ID（如评论ID、资源ID、或借阅记录ID）
    related_id = models.IntegerField(null=True, blank=True, verbose_name="关联业务ID")

    is_read = models.BooleanField(default=False, verbose_name="是否已读")
    created_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        db_table = 'tb_notifications'
        ordering = ['-created_time']
        verbose_name = "通知消息"

    def __str__(self):
        return f"[{self.get_category_display()}] -> {self.receiver.username}"
