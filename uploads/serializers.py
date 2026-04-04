from rest_framework import serializers
from resources.models import Resource, ResourceCategory, Unit
from django.conf import settings


class SmartResourceSerializer(serializers.ModelSerializer):
    """
    用于展示的序列化器：自动拼接 COS 完整地址
    """
    # 显示分类和单位的名称，而不是 ID
    category_name = serializers.CharField(source='category.name', read_only=True)
    unit_name = serializers.CharField(source='unit.name', read_only=True)
    owner_name = serializers.CharField(source='owner.username', read_only=True)

    # 核心：重写图片字段，输出完整 URL
    image = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        fields = [
            'id', 'name', 'image', 'category', 'category_name',
            'unit', 'unit_name', 'owner', 'owner_name',
            'can_borrow', 'views', 'description', 'created_time'
        ]

    def get_image(self, obj):
        if not obj.image:
            return None

        # 获取 COS 基础域名
        # 格式：https://<bucket>-<appid>.cos.<region>.myqcloud.com/
        bucket = settings.COS_STORAGE['BUCKET']
        region = settings.COS_STORAGE['REGION']
        base_url = f"https://{bucket}.cos.{region}.myqcloud.com/"

        # 转换为字符串路径
        image_path = str(obj.image)

        # 如果数据库存的是完整路径则不拼接，否则拼接
        if image_path.startswith('http'):
            return image_path
        return f"{base_url}{image_path}"


class ResourceSerializers(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    # 使用 MethodField 来自定义 image 的输出
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        # 注意：这里把 fields 里的 image 换成 image_url
        fields = ["id", "name", "category_name", "image_url", "can_borrow", "views"]

    def get_image_url(self, obj):
        # 如果没有图片，返回空
        if not obj.image:
            return None

        image_path = str(obj.image)

        # 判断是否已经是完整的 HTTP 链接（如果是之前本地存储的完整链接）
        if image_path.startswith('http'):
            return image_path