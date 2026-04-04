import time

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db import transaction
from .model_loader import classifier
from resources.models import Resource
from .utils import upload_file_to_cos
from .serializers import SmartResourceSerializer
from django.shortcuts import get_object_or_404


class MyUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # ==========================================================
        # ==========================================================
        if 'predict' in request.path:
            # 预识别通常是用户选图时单张发送，key 约定为 'image'
            file_obj = request.FILES.get('image')
            if not file_obj:
                return Response({"error": "请选择要识别的图片"}, status=status.HTTP_400_BAD_REQUEST)

            try:
                # 调用模型进行推理
                ai_cat_id, ai_label, confidence = classifier.predict(file_obj)
                return Response({
                    "status": "success",
                    "suggest_id": ai_cat_id,  # 1:书籍, 2:电子, 3:公共
                    "label": ai_label,  # 'book', 'electronic', 'public'
                    "confidence": float(confidence)
                })
            except Exception as e:
                return Response({"error": f"识别异常: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        user = request.user
        files = request.FILES.getlist('images')

        if len(files) > 4:
            return Response({"error": "一次最多只能上传 4 张图片"}, status=status.HTTP_400_BAD_REQUEST)
        if not files:
            return Response({"error": "请选择要上传的图片"}, status=status.HTTP_400_BAD_REQUEST)

        # 获取表单数据
        names = request.data.getlist('names')
        descriptions = request.data.getlist('descriptions')
        category_ids = request.data.getlist('category_ids')
        unit_ids = request.data.getlist('unit_ids')
        can_borrows = request.data.getlist('can_borrows')

        success_resources = []
        errors = []

        with transaction.atomic():
            for i in range(len(files)):
                file_obj = files[i]

                try:
                    # --- Step 1: AI 自动识别 ---
                    ai_cat_id, ai_label, confidence = classifier.predict(file_obj)

                    # 重要：识别后必须复位文件指针，否则随后的 COS 上传会上传 0 字节文件
                    file_obj.seek(0)

                    # --- Step 2: 分类决策逻辑 (用户纠错优先) ---
                    user_cat_id = category_ids[i] if i < len(category_ids) else None

                    # 判断用户是否真的选了（非空字符串且不为 0 或空）
                    if user_cat_id and str(user_cat_id).strip() and str(user_cat_id) != "0":
                        res_cat_id = int(user_cat_id)
                        is_ai_generated = False
                    else:
                        res_cat_id = ai_cat_id
                        is_ai_generated = True

                    # --- Step 3: 其他参数校验 ---
                    res_unit_id = unit_ids[i] if i < len(unit_ids) else None
                    if not res_cat_id or not res_unit_id:
                        errors.append(f"图片 '{file_obj.name}' 缺少分类或单位信息")
                        continue

                    # 名称处理
                    res_name = names[i].strip() if i < len(names) and names[
                        i].strip() else f"识别_{ai_label}_{int(time.time())}"

                    # 描述处理
                    raw_desc = descriptions[i].strip() if i < len(descriptions) else ""
                    if not raw_desc:
                        res_desc = f"AI 智能识别: {ai_label} (置信度: {confidence * 100:.1f}%)" if is_ai_generated else None
                    else:
                        res_desc = raw_desc

                    res_borrow = True
                    if i < len(can_borrows):
                        res_borrow = str(can_borrows[i]).lower() in ['true', '1']

                    # --- Step 4: 执行腾讯云上传 ---
                    cos_path = upload_file_to_cos(file_obj, user.email)
                    if not cos_path:
                        errors.append(f"图片 '{file_obj.name}' 同步到腾讯云失败")
                        continue

                    # --- Step 5: 保存到数据库 ---
                    new_resource = Resource.objects.create(
                        owner=user,
                        name=res_name[:64],
                        category_id=res_cat_id,
                        unit_id=res_unit_id,
                        description=res_desc,
                        image=cos_path,
                        can_borrow=res_borrow,
                        is_deleted=False,
                        views=0
                    )
                    success_resources.append(new_resource)

                except Exception as e:
                    errors.append(f"图片 '{file_obj.name}' 处理异常: {str(e)}")

        serializer = SmartResourceSerializer(success_resources, many=True)
        return Response({
            "status": "success" if len(success_resources) == len(files) else "partial_success",
            "data": serializer.data,
            "errors": errors
        }, status=status.HTTP_201_CREATED if success_resources else status.HTTP_400_BAD_REQUEST)


class MyResourceManagementView(APIView):
    """
    个人中心：我的上传管理
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        1. 获取当前用户上传的所有资源列表
        """
        user = request.user
        # 只查询 owner 为当前用户，且未被删除的资源
        # 按照创建时间倒序排列，让新上传的排在前面
        queryset = Resource.objects.filter(
            owner=user,
            is_deleted=False
        ).order_by('-created_time')

        serializer = SmartResourceSerializer(queryset, many=True)
        return Response(serializer.data)

    def delete(self, request, pk=None):
        """
        2. 删除指定的资源
        """
        user = request.user
        # 严格权限校验：获取资源 ID 且 owner 必须是当前请求用户
        # 这样可以防止恶意用户通过猜测 ID 删除别人的资源
        resource = get_object_or_404(Resource, pk=pk, owner=user)

        # 采用逻辑删除 (Soft Delete)，而不是直接从数据库物理删除
        # 这样可以保留历史数据，防止误删后无法找回
        resource.is_deleted = True
        resource.save()

        return Response({
            "status": "success",
            "message": f"资源 '{resource.name}' 已成功删除"
        }, status=status.HTTP_200_OK)
