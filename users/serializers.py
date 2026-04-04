from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    # 将 required 设置为 False，这样前端不传也不会报错
    confirmPassword = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['username', 'password', 'confirmPassword', 'email', 'role', 'college', 'major']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
            'college': {'required': False},  # 默认为可选
            'major': {'required': False},  # 默认为可选
        }

    def validate(self, attrs):
        # 只有当前端传了 confirmPassword 时，才进行一致性校验
        # 这样即便前端没传这个字段，注册也能成功
        confirm_password = attrs.get('confirmPassword')
        if confirm_password is not None:
            if attrs.get('password') != confirm_password:
                raise serializers.ValidationError({"confirmPassword": "两次输入的密码不一致"})
            # 2教师不准传专业
            role = attrs.get('role')
            major = attrs.get('major')

            if role == 'teacher' and major:
                # 如果是老师却传了专业，直接清空或报错，这里选择清空以保证兼容
                attrs['major'] = None
        return attrs

    def create(self, validated_data):
        # 无论前端传没传，这里都尝试 pop 掉，防止影响数据库操作
        validated_data.pop('confirmPassword', None)

        # 确保 avatar 等模型中可能存在的其他字段不会导致崩溃
        # 如果 avatar 在模型中是必填的，这里需要补一个默认值
        # validated_data['avatar'] = None

        return User.objects.create_user(**validated_data)


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'avatar_url', 'college', 'major', 'contact']
        read_only_fields = ['username', 'role']

    def validate(self, attrs):
        # 1. 安全检查：确保是在更新实例，且 role 确实是 teacher
        if self.instance and self.instance.role == 'teacher':
            # 2. 核心逻辑：如果是老师，无论前端传没传 major，都强制设为 None 或从数据中移除
            attrs['major'] = None

        # 3.如果是学生，可以强制校验 major 必填（可选）
        elif self.instance and self.instance.role == 'student':
            if not attrs.get('major') and not self.instance.major:
                raise serializers.ValidationError({"major": "学生身份必须填写专业"})

        return attrs


class LoginSerializer(serializers.Serializer):
    # 必须叫 email，且类型是 EmailField
    email = serializers.EmailField(required=True)
    # 必须叫 password
    password = serializers.CharField(required=True, write_only=True)


class DepartSerializer(serializers.ModelSerializer):
    # employee_name = serializers.SerializerMethodField()
    #
    # class Meta:
    #     model = User
    #     # 这句话就已经字段的效验，email=serializers.EmailField()
    #     fields = ['username', 'password', 'email', 'role', 'employee_name']
    #     extra_kwargs = {
    #         'password': {'write_only': True},
    #         'employee_name':{'read_only':True}  #只用于序列化时使用，不需要用户传入
    #     }
    #
    # # 传入的是对象
    # def get_employee_name(self, obj):
    #     return obj.manage.name

    # 方法二
    employee_name = serializers.CharField(source='depart.name', read_only=True)


class AdminUserManageSerializer(serializers.ModelSerializer):
    """
    后台管理系统专用：用户全量信息管理序列化器
    """
    # 格式化时间，方便后台管理界面直接展示
    date_joined = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)
    last_login = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)

    # 映射角色显示名称，让前端表格显示“管理员”而不是“admin”
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = User
        # 管理员需要看到的完整字段
        fields = [
            'id',
            'username',
            'email',
            'role',
            'role_display',
            'contact',
            'status',
            'avatar_url',
            'college',
            'major',
            'date_joined',
            'last_login',
            'is_active',  # 控制是否能登录系统
            'is_staff'  # 是否允许登录Django管理后台
        ]
        # 敏感信息或自动生成的字段设为只读，防止管理员误改
        read_only_fields = ['id', 'email', 'date_joined', 'last_login']

    def validate_status(self, value):
        """校验状态是否在预设范围内"""
        valid_statuses = ['active', 'disabled', 'frozen']
        if value not in valid_statuses:
            raise serializers.ValidationError("不支持的用户状态类型")
        return value
