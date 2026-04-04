from django.contrib.auth.models import AbstractUser
from django.db import models

from resources.models import Resource
from schoolmanage import settings


# 继承这个AbstractUserpassword不需要手动加密
class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', '学生'),
        ('teacher', '教师'),
        ('admin', '管理员'),
    )
    # email 在 AbstractUser 中已有，但你可以重新定义以增加 unique=True
    email = models.EmailField(unique=True, verbose_name='邮箱')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    contact = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系方式')
    status = models.CharField(max_length=20, default='active', verbose_name='账号状态')

    # --- 新增：为了适配个人中心 UI 的字段 ---
    avatar_url = models.URLField(max_length=500, blank=True, null=True,
                                 default="https://xiaolu96749-1316641885.cos.ap-beijing.myqcloud.com/default_img/img.png",
                                 verbose_name="头像地址")
    college = models.CharField(max_length=100, blank=True, null=True, verbose_name='学院')
    major = models.CharField(max_length=100, blank=True, null=True, verbose_name='专业', default="计算机专业")

    # 告诉 Django 用 email 作为登录的唯一标识（如果你想通过邮箱登录）
    USERNAME_FIELD = 'email'
    # 注册时必须填写的字段（除了 email 和 password）
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'tb_users'


class UserAuditLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="用户")

    # --- 核心连线：直接关联资源 ---
    resource = models.ForeignKey(
        Resource,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="关联资源"
    )
    action_type = models.CharField(max_length=50, verbose_name="行为类型")
    content = models.TextField(verbose_name="操作内容")
    ip_address = models.GenericIPAddressField(verbose_name="IP地址", null=True, blank=True)
    device_type = models.CharField(max_length=255, verbose_name="设备/浏览器", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="行为时间")

    class Meta:
        db_table = 'tb_user_audit_logs'
        verbose_name = "用户行为审计日志"
        ordering = ['-created_at']  # 后台表格默认显示最新记录
