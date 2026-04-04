import os
import django
import requests
import random
import time
from django.core.files import File
from tempfile import NamedTemporaryFile

# 1. 严格的环境初始化顺序
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'schoolmanage.settings')
django.setup()  # 必须先执行 setup

# 2. 只有在 setup 之后，才能导入模型
from resources.models import Resource, ResourceCategory, Unit

# Unsplash Key
ACCESS_KEY = 'QtmsKQ5qlcVgHJ88Y4gZSr9slpwzkNA6SCIzkyRNAMU'


def massive_import(keyword, category_name, total_count=10):
    print(f"\n🚀 开始导入 [{category_name}]，关键词: {keyword}...")

    # 1. 代理配置（请确保端口 7890 与你代理软件一致）
    my_proxies = {
        "http": "http://127.0.0.1:7890",
        "https": "http://127.0.0.1:7890",
    }

    try:
        # 获取基础数据
        cat = ResourceCategory.objects.get(name=category_name)
        units = list(Unit.objects.all())
        if not units:
            print("❌ 导入终止：单位表(Unit)为空，请先在后台添加单位。")
            return

        # 2. 获取图片列表 (走代理)
        url = f"https://api.unsplash.com/search/photos?query={keyword}&per_page={total_count}"
        headers = {"Authorization": f"Client-ID {ACCESS_KEY}"}

        response = requests.get(url, headers=headers, proxies=my_proxies, timeout=20, verify=False)
        results = response.json().get('results', [])

        count = 0
        for item in results:
            img_url = item['urls']['regular'] + "&w=600"

            # 3. 下载图片 (走代理)
            try:
                img_res = requests.get(img_url, proxies=my_proxies, timeout=20, verify=False)

                if img_res.status_code == 200:
                    img_temp = NamedTemporaryFile(delete=True)
                    img_temp.write(img_res.content)
                    img_temp.flush()

                    # 4. 创建资源并保存
                    res = Resource(
                        name=f"{keyword}-{item['id'][:4]}",
                        category=cat,
                        unit=random.choice(units),
                        views=random.randint(10, 500),
                        description=f"这是一份关于{keyword}的优质资源，自动导入系统。",
                        can_borrow=True
                    )
                    # 关键：save=True 会自动触发数据库保存
                    res.image.save(f"{item['id']}.jpg", File(img_temp), save=True)

                    count += 1
                    print(f"✅ 成功保存 ({count}/{total_count}): {res.name}")

            except Exception as e:
                print(f"❌ 单张图片下载失败 [{item['id']}]: {e}")

    except ResourceCategory.DoesNotExist:
        print(f"❌ 导入失败：分类 '{category_name}' 在数据库中不存在。")
    except Exception as e:
        print(f"❌ 导入过程出现异常: {e}")


if __name__ == "__main__":
    # 你截图里的分类名：书籍资料, 电子产品, 公共设施, 其他资源
    tasks = [
        ("Library Book", "书籍资料", 15),
        ("Gadgets", "电子产品", 10),
        ("Campus building", "公共设施", 5),
    ]
    for k, c, n in tasks:
        massive_import(k, c, n)