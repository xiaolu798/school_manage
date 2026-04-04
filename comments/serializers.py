# from rest_framework import serializers
# from .models import Comment
#
#
# class CommentSerializer(serializers.ModelSerializer):
#     username = serializers.CharField(source='user.username', read_only=True)
#     user_avatar = serializers.ImageField(source='user.avatar_url', read_only=True)
#
#     # 嵌套获取父级评论下的回复
#     replies = serializers.SerializerMethodField()
#     # 处理一下图片
#     resource_image = serializers.SerializerMethodField()
#
#     class Meta:
#         model = Comment
#         fields = ['id', 'username', 'user_avatar', 'content', 'created_at', 'replies']
#
#     def get_replies(self, obj):
#         # 同样按时间顺序获取子评论
#         child_comments = obj.replies.all().order_by('created_at')
#         return CommentSerializer(child_comments, many=True, context=self.context).data
#
#     """
#         自适应获取图片URL：
#         1. 如果字段为空，返回 None
#         2. 如果字段已经是 http 开头，直接返回 (COS数据)
#         3. 如果是相对路径，通过 request context 补全域名 (本地数据)
#     """
#
#     def get_resource_image(self, obj):
#         if not obj.resource.image:
#             return None
#         # obj此时相当于指的是comment
#         image_path = str(obj.resource.image)
#
#         # 情况 A：已经是完整 URL (说明是上传到腾讯云 COS 的数据)
#         if image_path.startswith('http'):
#             return image_path
#
#         # 情况 B：相对路径 (说明是本地 media 下的初始数据)
#         request = self.context.get('request')
#         if request:
#             # DRF 的 ImageField 在有 request context 时会自动处理本地路径补全
#             return request.build_absolute_uri(obj.resource.image.url)
#
#         # 备用方案：手动拼接本地测试地址
#         return f"http://127.0.0.1:8000/media/{image_path}"
from rest_framework import serializers
from .models import Comment


# 这是一个通用的基类，处理图片自适应逻辑
class BaseImageSerializer(serializers.ModelSerializer):
    def get_adaptive_url(self, image_field):
        if not image_field:
            return None

        image_path = str(image_field)

        # 情况 A：已经是完整 URL (COS数据)
        if image_path.startswith('http'):
            return image_path

        # 情况 B：相对路径 (本地 media)
        request = self.context.get('request')
        if request:
            # .url 会处理编码（如中文转义），build_absolute_uri 补全域名
            return request.build_absolute_uri(image_field.url)

        # 备用方案
        return f"http://127.0.0.1:8000/media/{image_path}"


class CommentSerializer(BaseImageSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    # 使用 MethodField 配合基类逻辑
    user_avatar = serializers.SerializerMethodField()
    resource_image = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'username', 'user_avatar', 'content', 'created_at', 'replies', 'resource_image']

    def get_user_avatar(self, obj):
        return self.get_adaptive_url(obj.user.avatar_url)

    def get_resource_image(self, obj):
        # 跨表从 resource 拿图
        return self.get_adaptive_url(obj.resource.image)

    def get_replies(self, obj):
        # 获取当前评论下的子回复
        child_comments = obj.replies.all().order_by('created_at')
        # 递归调用，记得传递 context 以保证子评论图片也不 404
        return CommentSerializer(child_comments, many=True, context=self.context).data

