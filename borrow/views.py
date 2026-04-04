from django.db.models import Count
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import *
from notifications.utils import *

# 1. 导入你写好的 AI 工具函数

"""
BorrowApplyView (POST): 负责“写”。通过 BorrowCreateSerializer 校验资源是否可借。

MyBorrowListView (GET): 负责“读”。通过 MyBorrowListSerializer 把带中文状态、带完整图片 URL 的数据吐给前端。
"""


class BorrowApplyView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BorrowCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            instance = serializer.save()

            # --- 核心改动：不再按状态分支，统一触发申请通知 ---
            # 直接给用户发“已提交”通知，无论 AI 说了什么
            create_notification(
                receiver=request.user,
                title="借阅申请已提交",
                content=f"资源《{instance.resource.name}》申请已提交，请等待管理员人工审核。",
                category='audit',
                related_id=instance.id
            )

            return Response({
                "status": True,
                "data": MyBorrowListSerializer(instance, context={'request': request}).data,
                "msg": "申请提交成功，请等待人工审核"
            })
        return Response({"status": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


"""
我的借用（一个页面）
GET /borrow/my/                  # 全部
GET /borrow/my/?status=pending   # 待审核
GET /borrow/my/?status=borrowed  # 已借出


前端只需要 Tabs 切换 status
"""


class MyBorrowListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        # 1. 单条详情：保持不变，Serializer 会处理新增的时间字段
        if pk:
            record = BorrowRecord.objects.filter(user=request.user, pk=pk).first()
            if not record:
                return Response({"status": False, "msg": "记录不存在"}, status=404)
            serializer = MyBorrowListSerializer(record, context={'request': request})
            return Response({"status": True, "data": serializer.data})

        # 2. 列表分页：建议使用 select_related 优化查询（因为涉及 Resource 模型）
        status_param = request.query_params.get('status')
        # 优化点：使用 select_related('resource') 减少 SQL 查询次数
        queryset = BorrowRecord.objects.filter(user=request.user).select_related('resource').order_by('-borrow_time')

        if status_param:
            queryset = queryset.filter(status=status_param)

        pg = PageNumberPagination()
        page_data = pg.paginate_queryset(queryset, request, view=self)
        serializer = MyBorrowListSerializer(page_data, many=True, context={'request': request})
        return pg.get_paginated_response(serializer.data)

    def delete(self, request, pk):
        """
        取消或删除借用记录
        """
        # 优化逻辑：pending 可以撤回，rejected 可以清理
        record = BorrowRecord.objects.filter(
            id=pk,
            user=request.user,
            status__in=['pending', 'rejected']
        ).first()

        if not record:
            return Response(
                {"status": False, "msg": "该申请无法撤回或删除（可能已在借用中）"},
                status=status.HTTP_400_BAD_REQUEST
            )

        record.delete()
        return Response({"status": True, "msg": "操作成功"})


class BorrowStatusCountView(APIView):
    def get(self, request):
        counts = BorrowRecord.objects.filter(user=request.user).values('status').annotate(total=Count('id'))

        # 初始模板，确保所有状态都有 0
        data = {
            "pending": 0,
            "approved": 0,
            "borrowed": 0,
            "returned": 0,
            "rejected": 0
        }

        # 用数据库查到的真实数据覆盖 0
        for item in counts:
            data[item['status']] = item['total']

        return Response({"status": True, "data": data})


"""管理员资源的审核和查看"""


class AdminBorrowAuditView(APIView):
    """
    后台管理专用：借用申请的人工审核接口
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        # 1. 身份拦截：确保只有管理员能审核
        if request.user.role != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)

        record = BorrowRecord.objects.filter(pk=pk).first()
        if not record:
            return Response({"status": False, "msg": "申请记录不存在"}, status=404)

        # 2. 获取审核动作：'approved' (通过) 或 'rejected' (拒绝)
        new_status = request.data.get('status')
        admin_note = request.data.get('reason', '')

        if new_status == 'approved':
            # 逻辑联动：审核通过后，记录变为“已通过”，资源设为“不可借用”
            record.status = 'approved'
            record.reject_reason = "管理员人工审核通过"

            # 修改关联资源的状态，防止物理冲突
            resource = record.resource
            resource.can_borrow = False
            resource.save()

            msg_title = "借用申请已通过"
            msg_content = f"您借用资源【{resource.name}】的申请已审核通过，请按时领取。"

        elif new_status == 'rejected':
            # 逻辑联动：审核拒绝，记录变为“已拒绝”，理由存入 reject_reason
            record.status = 'rejected'
            record.reject_reason = f"管理员驳回：{admin_note}"

            msg_title = "借用申请被驳回"
            msg_content = f"抱歉，您的借用申请未通过审核。原因：{admin_note}"
        else:
            return Response({"status": False, "msg": "无效的状态参数"}, status=400)

        record.save()

        # 3. 消息推送：实时通知用户审核结果
        create_notification(
            receiver=record.user,
            title=msg_title,
            content=msg_content,
            category='audit',
            related_id=record.id
        )

        return Response({
            "status": True,
            "msg": "审核处理成功",
            "current_status": record.status
        })


class AdminPendingListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if getattr(request.user, 'role', None) != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)

        # 包含待审核(pending)和AI已驳回(rejected)的记录
        # 使用 select_related 优化数据库查询性能
        queryset = BorrowRecord.objects.filter(
            status__in=['pending', 'rejected']
        ).select_related('user', 'resource').order_by('-borrow_time')

        # 使用新定义的管理端专用序列化器
        serializer = AdminBorrowAuditSerializer(queryset, many=True, context={'request': request})

        return Response({
            "status": True,
            "count": queryset.count(),
            "data": serializer.data
        })


class AdminResourceActionView(APIView):
    """
    后台管理专用：实物交接动作（领用与归还）
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if getattr(request.user, 'role', None) != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)
        action = request.data.get('action')  # 'take' (领用) 或 'return' (归还)
        record = BorrowRecord.objects.filter(pk=pk).first()

        if not record:
            return Response({"status": False, "msg": "记录不存在"}, status=404)

        # 动作 1：确认领用 (approved -> borrowed)
        if action == 'take':
            if record.status != 'approved':
                return Response({"status": False, "msg": "当前状态不可领用"}, status=400)
            record.status = 'borrowed'
            record.borrow_time = timezone.now()  # 记录真实的物理出库时间
            record.save()
            return Response({"status": True, "msg": "已确认领用，资源进入‘借用中’状态"})

        # 动作 2：确认归还 (borrowed -> returned)
        elif action == 'return':
            if record.status != 'borrowed':
                return Response({"status": False, "msg": "当前状态无需归还"}, status=400)

            record.status = 'returned'
            record.actual_return_time = timezone.now()
            record.save()
            # 甚至可以加一行逻辑判断是否逾期
            if record.actual_return_time > record.expected_return_time:
                print("该用户逾期了！")
            # 核心联动：释放资源，变回“可借用”
            resource = record.resource
            resource.can_borrow = True
            resource.save()

            return Response({"status": True, "msg": "已确认归还，资源已重新入库"})

        return Response({"status": False, "msg": "无效的操作"}, status=400)


class AdminActiveBorrowListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if getattr(request.user, 'role', None) != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)

        status_filter = request.query_params.get('status', None)

        # 1. 明确定义有效状态列表
        valid_statuses = ['approved', 'borrowed']

        # 2. 如果有参数且参数有效，则按该参数过滤；否则默认取所有活跃状态
        if status_filter in valid_statuses:
            queryset = BorrowRecord.objects.filter(status=status_filter)
        else:
            queryset = BorrowRecord.objects.filter(status__in=valid_statuses)

        # 3. 排序一定要有，按预计归还时间排序能让管理员优先看到紧迫的记录
        queryset = queryset.select_related('user', 'resource').order_by('expected_return_time')

        from .serializers import AdminBorrowAuditSerializer
        serializer = AdminBorrowAuditSerializer(queryset, many=True, context={'request': request})

        return Response({
            "status": True,
            "count": queryset.count(),  # 多返回一个 count 对前端渲染很有用
            "data": serializer.data
        })


"""用户点击资源确认和归还"""


class UserConfirmPickUpView(APIView):
    """
    用户动作：确认领用 (approved -> borrowed)
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        # 必须确保是用户自己的记录，且状态是 approved
        record = BorrowRecord.objects.filter(pk=pk, user=request.user, status='approved').first()
        if not record:
            return Response({"status": False, "msg": "记录不存在或状态不可领用"}, status=400)

        # 1. 修改状态
        record.status = 'borrowed'
        record.borrow_time = timezone.now()
        record.save()

        # 2. 锁定资源
        record.resource.can_borrow = False
        record.resource.save()

        return Response({"status": True, "msg": "领用成功"})


class UserConfirmReturnView(APIView):
    """
    用户动作：确认归还 (borrowed -> returned)
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        # 必须确保是用户自己的记录，且状态是 borrowed
        record = BorrowRecord.objects.filter(pk=pk, user=request.user, status='borrowed').first()
        if not record:
            return Response({"status": False, "msg": "记录不存在或状态不可归还"}, status=400)

        # 1. 修改状态
        record.status = 'returned'
        record.actual_return_time = timezone.now()
        record.save()

        # 2. 释放资源
        record.resource.can_borrow = True
        record.resource.save()

        return Response({"status": True, "msg": "归还成功，感谢配合"})


"""道奇提醒用户归还资源"""


class AdminManualRemindView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """后台看板：显示未来 12 小时内即将到期的记录"""
        if request.user.role != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)

        now = timezone.now()
        twelve_hours_later = now + timedelta(hours=12)

        queryset = BorrowRecord.objects.filter(
            status='borrowed',
            expected_return_time__gte=now,
            expected_return_time__lte=twelve_hours_later,
            actual_return_time__isnull=True
        ).select_related('user', 'resource')

        # 使用你的管理端序列化器
        serializer = AdminBorrowAuditSerializer(queryset, many=True)
        return Response({"status": True, "data": serializer.data})

    def post(self, request):
        """一键提醒按钮的后端实现"""
        if request.user.role != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)

        # 传入当前点击按钮的管理员对象
        count = check_and_send_upcoming_reminders(request.user)

        return Response({
            "status": True,
            "msg": f"操作成功，已向 {count} 位用户发送提醒通知"
        })
