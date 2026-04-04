from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    # 显示分类的可读文本 (例如：将 'comment' 显示为 '评论通知')
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    # 嵌套显示发送者的基本信息
    sender_name = serializers.CharField(source='sender.username', read_only=True)
    sender_avatar = serializers.SerializerMethodField()

    # 格式化时间
    created_time = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'title', 'content', 'category', 'category_display',
            'sender_name', 'sender_avatar', 'related_id',
            'is_read', 'created_time'
        ]

    def get_sender_avatar(self, obj):
        # 如果是系统通知，sender 可能为空
        if obj.sender and obj.sender.avatar_url:
            return obj.sender.avatar_url
        # 返回默认头像地址
        return "https://xiaolu96749-1316641885.cos.ap-beijing.myqcloud.com/admit_img/admit.png"


# 用户点击“全部标记为已读”
class NotificationUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['is_read']
