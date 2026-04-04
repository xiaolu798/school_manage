from .models import UserAuditLog


class UserAuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. 先获取响应
        response = self.get_response(request)

        # 2. 安全检查：使用 getattr 防止 request 没有 user 属性
        user = getattr(request, 'user', None)

        # 3. 增强逻辑判断：
        # - 确保 user 对象存在且已认证
        # - 排除管理员 (role != 'admin')
        # - 排除登录接口（防止在登录未完成时触发错误）
        if (user and
                user.is_authenticated and
                user.role in ['student', 'teacher'] and
                'login' not in request.path):

            try:
                # 记录行为
                UserAuditLog.objects.create(
                    user=user,
                    action_type=request.method,
                    content=f"访问了页面: {request.path}",
                    ip_address=self.get_client_ip(request),
                    device_type=request.headers.get('User-Agent', 'Unknown')[:250]
                )
            except Exception:
                # 即使日志记录失败，也不要让整个系统崩溃 (500)
                pass

        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip