from rest_framework import serializers
from .models import *


class LikeSerializers(serializers.ModelSerializer):
    # 通过 source 跨表获取关联资源的信息
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    resource_image = serializers.ImageField(source='resource.image', read_only=True)
    resource_id = serializers.IntegerField(source='resource.id', read_only=True)

    class Meta:
        model = Like
        # 返回给前端点赞列表的字段
        fields = ['id', 'resource_id', 'resource_name', 'resource_image', 'created_at']

