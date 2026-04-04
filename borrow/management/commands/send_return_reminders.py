from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from borrow.models import BorrowRecord
from notifications.utils import *


class Command(BaseCommand):
    def handle(self, *args, **options):
        # 1. 计算“明天”的时间范围
        now = timezone.now()
        tomorrow = now + timedelta(days=1)
        expiring_records = BorrowRecord.objects.filter(
            status='approved',
            expected_return_time__date=tomorrow.date()
        )
        count = 0
        for record in expiring_records:
            # 3. 获取用户对象
            target_user = record.user

            # 4. 调用你的消息创建工具
            create_notification(
                receiver=target_user,
                title="还书到期提醒",
                content=f"提醒：您借用的【{record.resource.name}】将于明天({tomorrow.date()})到期，请及时处理归还。",
                category='remind',
                related_id=record.id  # 关联借书记录 ID
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(f'成功发送 {count} 条还书提醒'))
