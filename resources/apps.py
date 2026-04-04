from django.apps import AppConfig
from gensim.models import KeyedVectors
import os
import sys


class ResourcesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'resources'
    verbose_name = '资源管理'

    # 定义一个存放模型的变量
    word2vec_model = None

    def ready(self):
        """
        Django 启动时会自动运行这个函数
        """
        # 避免在运行迁移命令（migrate）或测试时加载庞大的模型
        if 'runserver' in sys.argv:
            # 动态获取当前应用目录下的向量文件路径
            model_path = os.path.join(os.path.dirname(__file__), 'wiki.zh.text.vector')

            if os.path.exists(model_path):
                try:
                    print("--- [深度学习] 正在载入 Word2Vec 预训练模型... ---")
                    # 使用类变量存储，全局唯一
                    ResourcesConfig.word2vec_model = KeyedVectors.load_word2vec_format(
                        model_path,
                        binary=False
                    )
                    print(f"--- [深度学习] 模型载入成功！(路径: {model_path}) ---")
                except Exception as e:
                    print(f"--- [深度学习] 模型载入失败: {e} ---")
            else:
                print(f"--- [警告] 未找到模型文件: {model_path}，推荐功能将降级 ---")
