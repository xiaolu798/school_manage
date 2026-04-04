from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer


# 1. 获取通知列表
class NotificationListView(ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]  # 必须登录才能看消息

    def get_queryset(self):
        # 只返回发送给当前登录用户的通知，并按时间倒序排列
        return Notification.objects.filter(receiver=self.request.user).order_by('-created_time')


# 2. 标记已读逻辑
class MarkAsReadView(APIView):
    permission_classes = [IsAuthenticated]

    # 标记已读：用 POST 请求你刚才那个带 pk 的 MarkAsReadView。
    def post(self, request, pk=None):
        """
        如果带 pk，标记单条已读；如果不带 pk，标记全部已读
        """
        if pk:
            notification = Notification.objects.filter(receiver=request.user, pk=pk).first()
            if notification:
                notification.is_read = True
                notification.save()
                return Response({"status": True, "msg": "已读成功"})
        else:
            Notification.objects.filter(receiver=request.user, is_read=False).update(is_read=True)
            return Response({"status": True, "msg": "全部标记已读成功"})

        return Response({"status": False, "msg": "消息不存在"}, status=404)


# 3. 获取未读消息数量 (用于前端小红点)
class UnreadCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(receiver=request.user, is_read=False).count()
        return Response({"status": True, "unread_count": count})
