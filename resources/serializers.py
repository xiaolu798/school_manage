from rest_framework import serializers
from .models import *

from django.conf import settings


# 1. 基础分类序列化 (用于下拉框和筛选)
class ResourceCategorySerializers(serializers.ModelSerializer):
    class Meta:
        model = ResourceCategory
        fields = ["id", "name"]


# 2. 【新增】基础单位序列化 (用于上传页面的下拉框)
class UnitSerializers(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ["id", "name"]


class ResourcesDetailSerializers(serializers.ModelSerializer):
    # 外键还是要自定义字段，不然只会返回该字段的id
    category_info = serializers.SerializerMethodField()
    unit_info = serializers.SerializerMethodField()

    # 新增 image_url 字段
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        # 将 fields 中的 'image' 替换为 'image_url'
        fields = ["id", "name", "category_info", "unit_info", "image_url", "can_borrow", "created_time", "views"]

    def get_category_info(self, obj):
        return {
            "id": obj.category.id,
            "name": obj.category.name
        }

    def get_unit_info(self, obj):
        return {
            "id": obj.unit.id,
            "name": obj.unit.name
        }

    def get_image_url(self, obj):
        if not obj.image:
            return None

        image_path = str(obj.image)

        # 1. 如果已经是一个完整的 URL，直接返回（防止重复拼接）
        if image_path.startswith(('http://', 'https://')):
            return image_path

        # 2. 判断是否是腾讯云的对象存储路径
        # 根据你的代码，你上传到 COS 的路径都是以 'user_uploads/' 开头的
        if image_path.startswith('user_uploads/'):
            bucket = settings.COS_STORAGE['BUCKET']
            region = settings.COS_STORAGE['REGION']
            base_url = f"https://{bucket}.cos.{region}.myqcloud.com/"

            return f"{base_url}{image_path}"

        # 3. 剩下的就是本地资源 (如 'Campus bui resources/...')
        # 拼接 Django 的 MEDIA_URL (例如 /media/)
        # 注意：这里需要确保你的 settings.MEDIA_URL 设置正确'
        print(f"{settings.MEDIA_URL.rstrip('/')}/{image_path.lstrip('/')}")
        return f"{settings.MEDIA_URL.rstrip('/')}/{image_path.lstrip('/')}"


class ResourceSerializers(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    # 新增 image_url 字段
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        fields = ["id", "name", "category_name", "image_url", "can_borrow", "views"]

    def get_image_url(self, obj):
        if not obj.image:
            return None

        image_path = str(obj.image)

        # 1. 如果已经是一个完整的 URL，直接返回（防止重复拼接）
        if image_path.startswith(('http://', 'https://')):
            return image_path

        # 2. 判断是否是腾讯云的对象存储路径
        # 根据你的代码，你上传到 COS 的路径都是以 'user_uploads/' 开头的
        if image_path.startswith('user_uploads/'):
            bucket = settings.COS_STORAGE['BUCKET']
            region = settings.COS_STORAGE['REGION']
            base_url = f"https://{bucket}.cos.{region}.myqcloud.com/"

            return f"{base_url}{image_path}"

        # 3. 剩下的就是本地资源 (如 'Campus bui resources/...')
        # 拼接 Django 的 MEDIA_URL (例如 /media/)
        # 注意：这里需要确保你的 settings.MEDIA_URL 设置正确'

        return f"{settings.MEDIA_URL.rstrip('/')}/{image_path.lstrip('/')}"

