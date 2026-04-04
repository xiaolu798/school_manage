# 创建信息，将信息进行封装
from datetime import timedelta
from django.utils import timezone
from .models import Notification
from borrow.models import BorrowRecord  # 确保路径正确

"""
    封装创建信息的统一接口
    :param receiver: 用户对象 (接收消息的人)
    :param title: 消息标题
    :param content: 消息正文
    :param category: 消息分类 ('comment', 'reply', 'remind', 'return' 等)
    :param sender: 用户对象 (触发消息的人，系统消息可为 None)
    :param related_id: 关联的 ID (如资源 ID)
"""


def create_notification(receiver, title, content, category, sender=None, related_id=None):
    # 增加一个简单的安全判断：如果接收者不存在，直接返回 None，防止代码报错
    if not receiver:
        return None

    notification = Notification.objects.create(
        receiver=receiver,
        sender=sender,
        title=title,
        content=content,
        category=category,
        related_id=related_id
    )
    return notification


def check_and_send_upcoming_reminders(sender_user):
    """
    由管理员手动触发：提醒未来 12 小时内到期的用户
    """
    now = timezone.now()
    twelve_hours_later = now + timedelta(hours=12)

    # 筛选：借用中、12小时内到期、且还没归还的
    upcoming_records = BorrowRecord.objects.filter(
        status='borrowed',
        expected_return_time__gte=now,
        expected_return_time__lte=twelve_hours_later,
        actual_return_time__isnull=True
    ).select_related('user', 'resource')

    count = 0
    for record in upcoming_records:
        create_notification(
            receiver=record.user,
            sender=sender_user,  # 显式记录是哪个管理员点的提醒
            category='remind',
            title="还书临期提醒",
            content=f"管理员提示：您借用的《{record.resource.name}》将于 {record.expected_return_time.strftime('%H:%M')} 到期，请及时处理归还事宜。",
            related_id=record.id
        )
        count += 1
    return count
