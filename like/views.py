from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Like
from .serializers import *

# Create your views here.
"""点赞与取消点赞切换"""


class LikeChangeViews(APIView):
    def post(self, request):
        resource_id = request.data.get('resource_id')
        if not resource_id:
            return Response({
                "status": False,
                "msg": "缺少资源ID"
            })
        user = request.user
        # get_or_create 会自动检查是否已存在点赞记录
        """
        如果是新点赞：created 为 True，数据已经躺在 tb_likes 表里了。
        如果是取消点赞：created 为 False，你紧接着执行了 like_obj.delete()，这会立即从数据库删除该行。
        """
        like_obj, created = Like.objects.get_or_create(user=user, resource_id=resource_id)
        if not created:
            # 如果记录已存在，说明用户再次点击是想“取消点赞”
            like_obj.delete()
            return Response({
                "status": True,
                "action": "unlike",
                "msg": "已取消点赞",
                "count": Like.objects.filter(resource_id=resource_id).count()
            })
        # 如果是新创建，说明点赞成功
        return Response({
            "status": True,
            "action": "like",
            "msg": "点赞成功",
            "count": Like.objects.filter(resource_id=resource_id).count()
        })


class LikeListView(APIView):
    """个人中心：获取我点赞过的资源"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 按照点赞时间倒序排列
        likes = Like.objects.filter(user=request.user).order_by('-created_at')
        serializer = LikeSerializers(likes, many=True)
        return Response({
            "status": True,
            "data": serializer.data
        })
