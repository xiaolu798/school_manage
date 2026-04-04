import os
import django
import random

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "schoolmanage.settings")
django.setup()

from resources.models import Resource, ResourceCategory, Unit


def main():
    print("🚀 开始精简版数据初始化...")

    # 1. 创建核心分类
    # 使用 dict 方便后续根据名称快速引用
    categories = {}
    for i, name in enumerate(["书籍资料", "电子产品", "公共设施", "其他资源"], 1):
        cat, _ = ResourceCategory.objects.get_or_create(name=name, defaults={'sort': i})
        categories[name] = cat

    # 2. 创建常用单位
    units = {}
    for i, name in enumerate(["图书馆", "信息中心", "实验室", "学院公共"], 1):
        u, _ = Unit.objects.get_or_create(name=name, defaults={'sort': i})
        units[name] = u

    # 3. 资源数据列表
    # 你可以根据你 media/resources/ 文件夹下的实际文件名来修改
    resources_data = [
        # --- 书籍资料 ---
        {"name": "线性代数讲义", "cat": "书籍资料", "unit": "图书馆", "img": "resources/线性代数讲义.png", "desc": "包含向量空间、矩阵运算等核心内容，是理工科数学必备参考书。"},
        {"name": "高等数学660", "cat": "书籍资料", "unit": "图书馆", "img": "resources/高等数学660.png", "desc": "考研数学经典习题集，涵盖微积分、极限与导数，适合刷题提升。"},
        {"name": "高等数学张宇1000", "cat": "书籍资料", "unit": "图书馆", "img": "resources/高等数学张宇1000.png", "desc": "考研数学系列丛书，针对高数部分进行深度解析，包含大量真题模拟。"},

        # --- 电子产品 ---
        {"name": "播音室", "cat": "电子产品", "unit": "信息中心", "img": "resources/播音室.png", "desc": "配备专业话筒与隔音设备，用于校园广播录制与语音后期制作。"},
        {"name": "校园播音室", "cat": "电子产品", "unit": "信息中心", "img": "resources/校园播音室.png", "desc": "提供高品质录音环境，支持多人访谈录制，是校内音频创作的核心场所。"},
    ]

    # 4. 执行插入
    for item in resources_data:
        # 随机浏览量让首页“热门”效果更明显
        v_count = random.randint(10, 2000)

        resource, created = Resource.objects.update_or_create(
            name=item["name"],
            defaults={
                "category": categories[item["cat"]],
                "unit": units[item["unit"]],
                "image": item["img"],
                "can_borrow": True,
                "views": v_count
            }
        )

        status = "[+]" if created else "[*]"
        print(f"{status} {item['name']} | 分类: {item['cat']} | 热度: {v_count}")

    print("\n✅ 数据初始化完成！")


if __name__ == '__main__':
    main()
