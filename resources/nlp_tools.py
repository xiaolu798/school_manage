from gensim.models import KeyedVectors
import jieba
import numpy as np
import os

# 获取模型文件的绝对路径
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'wiki.zh.text.vector')


class Word2VecRecommender:
    _model = None

    @classmethod
    def get_model(cls):
        """单例模式：确保模型只加载一次"""
        if cls._model is None:
            print("正在加载深度学习模型，请稍候...")
            cls._model = KeyedVectors.load_word2vec_format(MODEL_PATH, binary=False)
            print("模型加载完毕！")
        return cls._model

    @classmethod
    def get_similarity(cls, word1, word2):
        """计算两个关键词的语义相似度"""
        model = cls.get_model()
        if word1 in model and word2 in model:
            return model.similarity(word1, word2)
        return 0
