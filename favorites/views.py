from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Favorite
from .serializers import *


class FavoriteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        resource_id = request.data.get('resource_id')
        user = request.user

        # 逻辑：存在则删除（取消），不存在则创建（收藏）
        fav, created = Favorite.objects.get_or_create(user=user, resource_id=resource_id)
        if not created:
            fav.delete()
            return Response({"status": True, "action": "unfavorite", "msg": "已取消收藏"})

        return Response({"status": True, "action": "favorite", "msg": "收藏成功"})


class FavoriteListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 获取当前用户的所有收藏，并按时间倒序
        favorites = Favorite.objects.filter(user=request.user).order_by('-created_at')

        serializer = FavoriteSerializer(favorites, many=True, context={'request': request})

        return Response({
            "status": True,
            "data": serializer.data
        })
