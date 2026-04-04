from rest_framework import serializers
from resources.models import Resource


class SmartRecommendSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Resource
        # 严格匹配你给出的字段列表
        fields = ["id", "name", "category_name", "image", "can_borrow", "views"]
