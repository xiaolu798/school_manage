import re
import os
import time
import uuid
from qcloud_cos import CosConfig, CosS3Client
from django.conf import settings


def upload_file_to_cos(file_obj, user_email):
    """
    改进逻辑：
    1. 增强路径安全性：将邮箱中所有非字母数字字符替换为下划线。
    2. 增加随机扰动：防止极低概率下的同用户同秒上传冲突。
    """
    config = CosConfig(
        Region=settings.COS_STORAGE['REGION'],
        SecretId=settings.COS_STORAGE['SECRET_ID'],
        SecretKey=settings.COS_STORAGE['SECRET_KEY']
    )
    client = CosS3Client(config)

    # 1. 邮箱路径归一化
    # 例如：Test.User-123@edu.cn -> u_test_user_123_edu_cn
    # [a-zA-Z0-9] 以外的字符全部换成 _
    safe_folder = re.sub(r'[^a-zA-Z0-9]', '_', user_email.lower())
    safe_folder = f"u_{safe_folder}"

    # 2. 生成唯一文件名 (时间戳 + 8位随机UUID)
    ext = os.path.splitext(file_obj.name)[-1]
    unique_suffix = uuid.uuid4().hex[:8]
    timestamp = time.strftime('%Y%m%d_%H%M%S')
    # 最终文件名示例：20260221_205015_a1b2c3d4.jpg
    unique_name = f"{timestamp}_{unique_suffix}{ext}"

    # 3. 最终 COS 路径
    cos_path = f"user_uploads/{safe_folder}/{unique_name}"

    try:
        client.put_object(
            Bucket=settings.COS_STORAGE['BUCKET'],
            Body=file_obj,
            Key=cos_path,
            StorageClass='STANDARD',
            ContentType=file_obj.content_type
        )
        return cos_path
    except Exception as e:
        # 这里建议加入日志记录
        print(f"COS Upload Error for {user_email}: {str(e)}")
        return None