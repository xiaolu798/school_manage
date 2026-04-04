import os
import django

# 1. 启动 Django 环境（如果你在项目根目录运行）
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'schoolmanage.settings')
django.setup()

from django.conf import settings
from qcloud_cos import CosConfig, CosS3Client


def upload_default_img():
    conf = settings.COS_STORAGE
    config = CosConfig(Region=conf['REGION'], SecretId=conf['SECRET_ID'], SecretKey=conf['SECRET_KEY'])
    client = CosS3Client(config)
    local_file = 'E:\schoolmanage\img.png'
    # 路径对齐你桶里的文件夹 default_img
    cos_key = 'default_img/img.png'

    with open(local_file, 'rb') as fp:
        client.put_object(
            Bucket=conf['BUCKET'],
            Body=fp,
            Key=cos_key,
            StorageClass='STANDARD',
            ContentType='image/png'  # 指定类型，防止浏览器变成下载
        )

    url = f"https://{conf['BUCKET']}.cos.{conf['REGION']}.myqcloud.com/{cos_key}"
    print(f"默认头像上传成功！地址为: {url}")
    return url


if __name__ == '__main__':
    upload_default_img()
