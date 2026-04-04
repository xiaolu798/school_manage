from rest_framework import serializers
from .models import Favorite  # 建议明确导入模型


class FavoriteSerializer(serializers.ModelSerializer):
    # 嵌套显示资源的基本信息，方便前端直接渲染列表
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    resource_image = serializers.ImageField(source='resource.image', read_only=True)

    # 必须把配置写在 Meta 类里
    class Meta:
        model = Favorite
        fields = ['id', 'resource', 'resource_name', 'resource_image', 'created_at']
