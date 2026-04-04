from django.db import models
from django.conf import settings
from resources.models import Resource


class BorrowRecord(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审核'),  # 用户已申请，管理员还没看
        ('approved', '待领用'),  # 管理员已通过，等用户来取
        ('borrowed', '借用中'),  # 用户已领用，东西在用户手里
        ('returned', '已归还'),  # 用户已还回，流程结束
        ('rejected', '已拒绝'),  # 申请被驳回
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='borrow_records',
        verbose_name='借用人'
    )

    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        related_name='borrow_records',
        verbose_name='资源'
    )
    # 1. 建议将原来的 return_time 改名为 actual_return_time (实际归还时间)
    actual_return_time = models.DateTimeField(null=True, blank=True, verbose_name="实际归还时间")

    # 2. 新增：预计归还时间 (用户在申请时填写的，用于到期预警)
    expected_return_time = models.DateTimeField(verbose_name="预计归还时间")

    # 3. 新增：开始使用时间 (如果不一定是现在就开始用的话)
    start_use_time = models.DateTimeField(verbose_name="计划使用时间")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    borrow_time = models.DateTimeField(auto_now_add=True)
    # --- 新增：用户填写的申请理由 ---
    apply_reason = models.TextField(null=True, blank=True, verbose_name="申请理由")
    reject_reason = models.CharField(max_length=255, null=True, blank=True, verbose_name="管理员拒绝原因")

    class Meta:
        verbose_name = '借用记录'
        verbose_name_plural = verbose_name

    def __str__(self):
        # 将 self.user.username 改为 self.user.email
        return f"{self.user.email} - {self.resource.name} ({self.get_status_display()})"
