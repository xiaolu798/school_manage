from django.shortcuts import render
from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView

from borrow.models import BorrowRecord
from .serializers import *
from .models import *
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from notifications.utils import create_notification
from recommendations.utils import record_user_action


# Create your views here.
# 热门资源接口
class HotResourceListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 核心逻辑：按 views (浏览量) 倒序排序，取前 4 个
        queryset = Resource.objects.filter(
            is_deleted=False
        ).order_by("-views")[:4]

        # 复用已有的列表序列化器
        ser = ResourceSerializers(queryset, many=True)
        return Response({"status": True, "data": ser.data})


class ResourcesView(APIView):
    permission_classes = [IsAuthenticated]  # 确保这一行在类里

    def get(self, request, *args, **kwargs):
        queryset = Resource.objects.filter(
            is_deleted=False
        ).order_by("-id")

        # 分类筛选
        # 结论一句话：
        # 👉 它是从 URL 后面的查询参数（query string）里取的
        # 通常是get请求
        category_id = request.query_params.get("category_id")
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        # 关键词搜索
        keyword = request.query_params.get("keyword")
        if keyword:
            queryset = queryset.filter(name__icontains=keyword)

        # 分页
        pg = PageNumberPagination()
        pg_resource = pg.paginate_queryset(queryset, request, view=self)
        ser = ResourceSerializers(pg_resource, many=True)
        return pg.get_paginated_response(ser.data)


# 1. 资源中心的分类接口 (用于下拉框和筛选)
class ResourceCategoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 按 sort 权重和 id 排序，保证顺序稳定
        queryset = ResourceCategory.objects.all().order_by("sort", "id")
        ser = ResourceCategorySerializers(queryset, many=True)
        return Response({"status": True, "data": ser.data})


# 2. 所属单位接口 (用于上传页面的下拉框)
class ResourceUnitView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 对应你数据库里的 Unit 模型，按 sort 排序
        queryset = Unit.objects.all().order_by("sort", "id")
        # 确保你在 serializers.py 里已经写了 UnitSerializers
        ser = UnitSerializers(queryset, many=True)
        return Response({"status": True, "data": ser.data})


# 修改：资源详情页 (增加了浏览量计数逻辑)
class ResourceDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            resource_object = Resource.objects.get(pk=pk, is_deleted=False)
        except Resource.DoesNotExist:
            return Response(
                {"detail": "资源不存在"},
                status=status.HTTP_404_NOT_FOUND
            )
        # 【新增】记录“查看”行为
        record_user_action(request.user, resource_object, 'view')
        # 1. 浏览量计数逻辑 (原有)
        resource_object.views += 1
        resource_object.save(update_fields=['views'])

        # 2. --- 新增语义推荐逻辑 ---
        recommend_queryset = resource_object.get_semantic_recommendations(top_n=5)

        # 使用你现有的序列化器对推荐列表进行序列化
        # 推荐列表只需要展示简略信息
        recommend_ser = ResourceSerializers(recommend_queryset, many=True)

        # 3. 组装返回数据
        # 原有的详情数据
        detail_ser = ResourcesDetailSerializers(resource_object)

        return Response({
            "status": True,
            "data": detail_ser.data,
            "recommendations": recommend_ser.data  # 将推荐数据传给前端
        })


# class ResourceBorrowActionView(APIView):
#     """
#     处理借阅相关的动作（如申请、审批通过）
#     """
#     permission_classes = [IsAuthenticated]
#
#     def post(self, request, pk):
#         # 这里的 pk 是 BorrowRecord 的 ID
#         try:
#             borrow_record = BorrowRecord.objects.get(pk=pk)
#             action = request.data.get('action')  # 'approve' 或 'reject'
#
#             if action == 'approve':
#                 borrow_record.status = 'borrowed'  # 已借出
#                 borrow_record.save()
#
#                 # 发送“借阅成功”通知
#                 create_notification(
#                     receiver=borrow_record.user,
#                     category='borrow',
#                     title="借阅申请已通过",
#                     content=f"您的借阅申请《{borrow_record.resource.name}》已被管理员批准，请准时归还。",
#                     related_id=borrow_record.resource.id
#                 )
#                 return Response({"status": True, "msg": "审批成功，已通知用户"})
#
#             elif action == 'reject':
#                 # 这里可以根据你的 CATEGORY_CHOICES 决定是否用 'system' 类发拒绝通知
#                 create_notification(
#                     receiver=borrow_record.user,
#                     category='system',
#                     title="借阅申请未通过",
#                     content=f"抱歉，您的借阅申请《{borrow_record.resource.name}》未被通过。",
#                     related_id=borrow_record.resource.id
#                 )
#                 return Response({"status": True, "msg": "已拒绝申请"})
#
#         except BorrowRecord.DoesNotExist:
#             return Response({"status": False, "msg": "记录不存在"}, status=404)
#
#
# class ResourceReturnView(APIView):
#     """
#     处理资源归还的接口
#     """
#     permission_classes = [IsAuthenticated]
#
#     def post(self, request, pk):
#         try:
#             # 1. 查找该用户正在借用中的该资源记录
#             # 使用 .select_related('resource') 可以减少后续获取 resource.name 时的数据库查询
#             borrow_record = BorrowRecord.objects.filter(
#                 user=request.user,
#                 resource_id=pk,
#                 status='borrowed'
#             ).select_related('resource').first()
#
#             if not borrow_record:
#                 return Response({
#                     "status": False,
#                     "msg": "未找到正在借用中的相关记录"
#                 }, status=status.HTTP_404_NOT_FOUND)
#
#             # 2. 修改业务状态
#             # 这里的状态 'returned' 完美对应你图片中的 STATUS_CHOICES
#             borrow_record.status = 'returned'
#             borrow_record.return_time = timezone.now()
#             borrow_record.save()
#
#             # 3. 发送归还通知
#             # 这里的 category='return' 完美对应你图片中的 CATEGORY_CHOICES
#             create_notification(
#                 receiver=request.user,
#                 sender=None,
#                 category='return',
#                 title="归还成功",
#                 content=f"您已成功归还资源《{borrow_record.resource.name}》，感谢您的配合。",
#                 related_id=pk
#             )
#
#             return Response({"status": True, "msg": "归还成功，已发送通知"})
#
#         except Exception as e:
#             # 打印错误方便后台调试
#             print(f"Return Error: {str(e)}")
#             return Response({"status": False, "msg": "服务器处理归还失败"}, status=500)
