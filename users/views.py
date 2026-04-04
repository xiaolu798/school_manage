import uuid

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from qcloud_cos import CosConfig, CosS3Client
from .serializers import RegisterSerializer, LoginSerializer, UserProfileSerializer, AdminUserManageSerializer
from django.contrib.auth import authenticate
from users.models import *
import jwt
import datetime
from django.conf import settings

"""
instance 用在「处理已有对象」的场景
data 用在「接收前端数据」的场景
"""


class RegisterView(APIView):
    # 核心：排除全局认证和权限，否则没登录的用户无法注册
    authentication_classes = []
    permission_classes = []

    # 修改 RegisterView 中的错误返回逻辑
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'status': True,
                'msg': '注册成功',
            }, status=status.HTTP_201_CREATED)

        # 提取第一条错误信息给前端 msg，这样前端可以直接 ElMessage.error(res.msg)
        # 而不需要去解析复杂的 errors 对象
        first_error = list(serializer.errors.values())[0][0]
        return Response({
            'status': False,
            'msg': f'注册失败: {first_error}',
            'errors': serializer.errors  # 依然保留详细错误供调试
        }, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user = authenticate(request, email=email, password=password)
        if not user:
            return Response(
                {'status': False, 'msg': '邮箱或密码错误'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if getattr(user, 'status', None) == 'frozen':
            return Response(
                {'status': False, 'msg': '账号已被冻结'},
                status=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)
        refresh['role'] = user.role
        refresh['username'] = user.username

        return Response({
            'status': True,
            'msg': '登录成功',
            'data': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user_id': user.id,
                'username': user.username,
                'role': user.role
            }
        })


# 用户中心的展示信息
class UserCenterView(APIView):
    permission_classes = [IsAuthenticated]
    """
    特性data=request.datainstance=request.user主要目的接收并检查用户输入的数据读取并返回已有的数据操作对象原始的 Dict (字典)Model Instance (模型对象)典型状态发生在操作开始时（如登录、注册）发生在操作结束时（如查看个人中心）后续关键操作必须调用 .is_valid()直接调用 .data 获取结果
    """
    def get(self, request):
        # 获取当前用户
        serializer = UserProfileSerializer(instance=request.user)
        return Response({"status": True, "data": serializer.data})

    def post(self, request):
        """点击‘保存修改’时调用"""
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"status": True, "msg": "个人资料更新成功", "data": serializer.data})
        return Response({"status": False, "msg": serializer.errors})


class AvatarUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # 1. 获取前端传来的文件对象
        file_obj = request.FILES.get('avatar')

        if not file_obj:
            return Response({"status": False, "msg": "未检测到文件上传"})
        # 2. 生成唯一文件名，防止重名覆盖
        ext = file_obj.name.split('.')[-1]
        file_name = f"{uuid.uuid4()}.{ext}"
        # 存放在 COS 的路径，建议按用户 ID 或日期分文件夹
        cos_key = f"avatars/{request.user.id}/{file_name}"

        try:
            # 3. 初始化 COS 客户端
            conf = settings.COS_STORAGE
            config = CosConfig(Region=conf['REGION'], SecretId=conf['SECRET_ID'], SecretKey=conf['SECRET_KEY'])
            client = CosS3Client(config)

            # 4. 执行上传
            client.put_object(
                Bucket=conf['BUCKET'],
                Body=file_obj,
                Key=cos_key,
                StorageClass='STANDARD',
                ContentType=file_obj.content_type
            )

            # 5. 拼接访问 URL
            new_avatar_url = f"https://{conf['BUCKET']}.cos.{conf['REGION']}.myqcloud.com/{cos_key}"

            # 6. 同步到数据库
            user = request.user
            user.avatar_url = new_avatar_url
            user.save()

            return Response({
                "status": True,
                "msg": "头像上传成功",
                "url": new_avatar_url
            })

        except Exception as e:
            return Response({"status": False, "msg": f"上传失败: {str(e)}"})


class AdminPortalLoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        # 1. 获取前端传来的邮箱和密码
        email = request.data.get('email')
        password = request.data.get('password')

        # 2. 执行认证
        user = authenticate(email=email, password=password)

        # 3. 判断是否为 superadmin (即角色为 admin)
        if user and user.is_active and user.role == 'admin':
            # 签发 JWT
            refresh = RefreshToken.for_user(user)

            return Response({
                "code": 200,
                "msg": "管理员登录成功",
                "data": {
                    "token": str(refresh.access_token),
                    "username": user.username,
                    "role": user.role,
                    "avatar": user.avatar_url
                }
            })

        # 4. 权限拦截
        return Response({
            "code": 403,
            "msg": "登录失败：账号信息错误或无管理员权限"
        }, status=403)


# def patch(self, request, pk):
#     """
#     后台管理：一键封禁/解封 (修改 is_active 或 status)
#     pk 是用户的 ID
#     """
#     if request.user.role != 'admin':
#         return Response({"status": False, "msg": "权限不足"}, status=403)
#
#     user_obj = User.objects.filter(pk=pk).first()
#     if not user_obj:
#         return Response({"status": False, "msg": "用户不存在"}, status=404)
#
#     # 接收前端传来的 is_active (True/False) 或 status
#     is_active = request.data.get('is_active')
#     if is_active is not None:
#         user_obj.is_active = is_active
#         user_obj.save()
#
#     return Response({"status": True, "msg": "操作成功"})

class AdminUserListView(APIView):
    """
    后台管理：查看和管理所有用户
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 角色拦截：非管理员无法获取用户列表
        if request.user.role != 'admin':
            return Response({"status": False, "msg": "权限不足"}, status=403)

        users = User.objects.all().order_by('-date_joined')
        serializer = AdminUserManageSerializer(users, many=True)
        return Response({
            "code": 200,
            "data": serializer.data
        })

    def patch(self, request, pk):
        # 1. 权限判断
        if request.user.role != 'admin':
            return Response({"msg": "权限不足"}, status=403)

        user_obj = User.objects.filter(pk=pk).first()
        if not user_obj:
            return Response({"msg": "用户不存在"}, status=404)

        # 2. 这里的 serializer 才是重点！
        # 使用 partial=True 允许只更新部分字段
        serializer = AdminUserManageSerializer(user_obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()  # 自动处理所有字段保存，不需要手动写 is_active = ...
            return Response({"code": 200, "msg": "操作成功"})

        return Response(serializer.errors, status=400)  # 报错时告诉前端哪里错了
