import tensorflow as tf
import numpy as np
import os
import io  # 必须导入这个库
from PIL import Image # 确保安装了 Pillow
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.resnet50 import preprocess_input


class CampusClassifier:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CampusClassifier, cls).__new__(cls)
            # 路径请根据你实际存放 campus_resnet_optimized.keras 的位置调整
            model_path = os.path.join(os.path.dirname(__file__), 'campus_resnet_optimized.keras')
            cls._instance.model = tf.keras.models.load_model(model_path)
            # 类别映射：必须与训练时的文件夹字母序一致
            cls._instance.class_names = ['book', 'electronic', 'public']
            # 映射到数据库 id
            cls._instance.id_map = {'book': 1, 'electronic': 2, 'public': 3}
        return cls._instance

    def predict(self, file_obj):
        # --- 核心修改：将 Django 的 InMemoryUploadedFile 转为 BytesIO ---
        # 这样 load_img 才能正确读取内存中的图片数据
        img_bytes = file_obj.read()
        img_stream = io.BytesIO(img_bytes)

        # 1. 使用 stream 加载图片
        # target_size 必须与你训练时一致
        img = image.load_img(img_stream, target_size=(224, 224))

        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)

        # 2. 执行预处理
        img_array = preprocess_input(img_array)

        # 3. 推理
        preds = self.model.predict(img_array)
        probs = tf.nn.softmax(preds[0]).numpy()
        idx = np.argmax(probs)

        # 对应你数据库的 ID：1:书籍, 2:电子, 3:公共
        return self.id_map[self.class_names[idx]], self.class_names[idx], probs[idx]


# 初始化单例
classifier = CampusClassifier()