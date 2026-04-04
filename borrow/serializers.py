from rest_framework import serializers
from .models import *
from resources.models import Resource
from .utils import get_ai_audit_result
from django.utils import timezone


# 场景	Serializer
# 申请借用	BorrowCreateSerializer
# 我的借用列表	BorrowListSerializer
# 借用详情	BorrowDetailSerializer

class BorrowCreateSerializer(serializers.ModelSerializer):
    resource_id = serializers.IntegerField(write_only=True)
    # 显式定义 apply_reason，确保它是必填的，且限制最小长度
    apply_reason = serializers.CharField(
        min_length=5,
        max_length=500,
        error_messages={
            "min_length": "申请理由太简短了，请至少输入5个字。",
            "required": "申请理由是必填项"
        }
    )

    class Meta:
        model = BorrowRecord
        fields = ['resource_id', 'apply_reason', 'start_use_time', 'expected_return_time']

    def validate(self, data):
        """
        全量校验：包含资源状态、时间逻辑、分类时限
        """
        user = self.context['request'].user
        resource_id = data.get('resource_id')
        resource = Resource.objects.filter(id=resource_id, is_deleted=False).first()

        # 1. 基础资源校验
        if not resource:
            raise serializers.ValidationError({"resource_id": "资源不存在"})
        if not resource.can_borrow:
            raise serializers.ValidationError({"resource_id": "该资源当前不可借用"})
        if hasattr(resource, 'owner') and resource.owner == user:
            raise serializers.ValidationError({"resource_id": "不能借用自己发布的资源"})

        # 2. 重复申请校验
        exists = BorrowRecord.objects.filter(
            user=user,
            resource_id=resource_id,
            status__in=['pending', 'approved', 'borrowed']
        ).exists()
        if exists:
            raise serializers.ValidationError("你已有该资源的申请或正在借用中，请勿重复提交")

        # 3. 时间逻辑校验
        start = data.get('start_use_time')
        end = data.get('expected_return_time')

        if start < timezone.now():
            raise serializers.ValidationError({"start_use_time": "计划使用时间不能早于当前时间"})
        if end <= start:
            raise serializers.ValidationError({"expected_return_time": "预计归还时间必须晚于开始时间"})

        # 4. 业务规则：分类时长限制
        # 根据你之前的分类：["书籍资料", "电子产品", "公共设施", "其他资源"]
        limit_map = {
            "书籍资料": 30,
            "电子产品": 3,
            "公共设施": 1,
            "其他资源": 7
        }
        max_days = limit_map.get(resource.category, 7)
        delta_days = (end - start).total_seconds() / 86400

        if delta_days > max_days:
            raise serializers.ValidationError(
                f"借用失败：{resource.category}类资源单次最长借用时间为 {max_days} 天"
            )

        return data

    def create(self, validated_data):
        user = self.context['request'].user
        reason = validated_data['apply_reason']

        # --- 核心：AI 自动审核环节 (初筛) ---
        ai_res = get_ai_audit_result(reason)
        ai_label = ai_res['label']  # 1: 正当, 0: 敷衍

        # 逻辑：
        # AI = 1 -> 'pending' (进入管理员终审池)
        # AI = 0 -> 'rejected' (直接驳回)
        if ai_label == 1:
            initial_status = 'pending'
            ai_msg = "AI初审通过，等待管理员终审"
        else:
            initial_status = 'rejected'
            ai_msg = f"系统自动驳回：{ai_res['msg']}"

        # 保存记录
        return BorrowRecord.objects.create(
            user=user,
            resource_id=validated_data['resource_id'],
            apply_reason=reason,
            start_use_time=validated_data['start_use_time'],
            expected_return_time=validated_data['expected_return_time'],
            status=initial_status,
            reject_reason=ai_msg
        )


class MyBorrowListSerializer(serializers.ModelSerializer):
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    resource_image = serializers.ImageField(source='resource.image', read_only=True)
    resource_category = serializers.CharField(source='resource.category', read_only=True)
    status_text = serializers.CharField(source='get_status_display', read_only=True)

    # 【新增】明确将 AI 的建议提取出来，前端直接用 item.ai_suggestion 即可
    ai_suggestion = serializers.SerializerMethodField()

    class Meta:
        model = BorrowRecord
        fields = [
            'id', 'resource_name', 'resource_image', 'resource_category',
            'status', 'status_text', 'start_use_time', 'expected_return_time',
            'apply_reason', 'reject_reason', 'ai_suggestion'
        ]

    def get_ai_suggestion(self, obj):
        # 逻辑：如果状态是 pending，尝试从 apply_reason 中提取 AI 建议
        # 或者如果你在 create 时把 AI 建议存入了 reject_reason，这里直接返回 reject_reason
        if obj.status == 'pending':
            # 这里是你提取逻辑，假设存储格式为 "理由 \n\n[AI审核建议]: 建议内容"
            if "[AI审核建议]:" in str(obj.apply_reason):
                return obj.apply_reason.split("[AI审核建议]:")[-1].strip()
        return None


class AdminBorrowAuditSerializer(serializers.ModelSerializer):
    # 显式提取申请人信息
    applicant_name = serializers.CharField(source='user.username', read_only=True)
    applicant_email = serializers.CharField(source='user.email', read_only=True)

    # 显式提取资源信息
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    resource_category = serializers.CharField(source='resource.category', read_only=True)

    # 状态的中文展示
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = BorrowRecord
        fields = [
            'id',
            'applicant_name',
            'applicant_email',
            'resource_name',
            'resource_category',
            'apply_reason',
            'reject_reason',
            'status',
            'status_display',
            'start_use_time',
            'expected_return_time',
            'borrow_time'
        ]
