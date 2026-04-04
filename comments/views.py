from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import Comment
from .serializers import CommentSerializer
from notifications.utils import create_notification


class CommentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, resource_id):
        # 使用 select_related 一次性查出用户信息，避免数据库压力过大
        comments = Comment.objects.filter(
            resource_id=resource_id,
            parent=None
        ).select_related('user').order_by('created_at')

        serializer = CommentSerializer(comments, many=True, context={'request': request})
        return Response({"status": True, "data": serializer.data})

    def post(self, request, resource_id):
        content = request.data.get('content')
        parent_id = request.data.get('parent_id') or None

        if not content or not content.strip():
            return Response({"status": False, "msg": "评论内容不能为空"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            new_comment = Comment.objects.create(
                user=request.user,
                resource_id=resource_id,
                content=content,
                parent_id=parent_id
            )

            # --- 2. 触发通知逻辑 ---
            resource = new_comment.resource

            # 场景 A: 回复他人的评论 (Comment 里的关联字段通常是 user)
            if new_comment.parent:
                if new_comment.parent.user != request.user:
                    create_notification(
                        receiver=new_comment.parent.user,
                        sender=request.user,
                        category='reply',
                        title="收到新回复",
                        content=f"{request.user.username} 回复了你的评论",
                        related_id=resource_id
                    )

            # 场景 B: 直接评论资源 (根据你的新模型，将 resource.user 改为 resource.owner)
            else:
                # 核心修正：使用你新定义的 owner 字段
                if hasattr(resource, 'owner') and resource.owner and resource.owner != request.user:
                    create_notification(
                        receiver=resource.owner,
                        sender=request.user,
                        category='comment',
                        title="资源新评论",
                        content=f"有人评论了你的资源《{resource.name}》",
                        related_id=resource_id
                    )
                # 如果没有 owner (系统资源)，则静默跳过通知逻辑

            serializer = CommentSerializer(new_comment, context={'request': request})
            return Response({
                "status": True,
                "msg": "发布成功",
                "data": serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            # 这里的 500 错误会在控制台打印具体原因，方便你调试
            return Response({"status": False, "msg": f"发布失败: {str(e)}"}, status=500)
