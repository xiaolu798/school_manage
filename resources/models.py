from django.conf import settings

from django.db import models

import jieba
import numpy as np
import os


# Create your models here.

class ResourceCategory(models.Model):
    name = models.CharField(
        max_length=32,
        unique=True,
        verbose_name="分类名称"
    )

    sort = models.IntegerField(default=0, verbose_name="排序")

    class Meta:
        verbose_name = "资源分类"
        verbose_name_plural = verbose_name
        ordering = ["sort", "id"]

    def __str__(self):
        return self.name


# resources/models/unit.py

class Unit(models.Model):
    name = models.CharField(
        max_length=64,
        unique=True,
        verbose_name="所属单位"
    )

    sort = models.IntegerField(default=0, verbose_name="排序")

    class Meta:
        verbose_name = "单位"
        verbose_name_plural = verbose_name
        ordering = ["sort", "id"]

    def __str__(self):
        return self.name


# resources/models/resource.py


class Resource(models.Model):
    # 新增：关联发布人
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # 如果用户注销，资源依然保留（设为null）
        null=True,  # 允许为空，兼容你目前已有的“系统发布”资源
        blank=True,  # 后台管理中可以不填
        verbose_name="发布人",
        related_name="uploaded_resources"
    )
    name = models.CharField(max_length=64, verbose_name="资源名称")
    category = models.ForeignKey(
        ResourceCategory,
        on_delete=models.PROTECT,
        related_name="resources"
    )
    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT,
        related_name="resources"
    )
    is_deleted = models.BooleanField(default=False, verbose_name="是否删除")
    # 新增字段
    views = models.PositiveIntegerField(default=0, verbose_name="浏览量")
    # 可选：如果你想手动把某些课本置顶，可以加这个字段
    is_recommended = models.BooleanField(default=False, verbose_name="官方推荐")
    description = models.TextField(null=True, blank=True, verbose_name="资源描述")
    image = models.ImageField(upload_to="resources/", null=True, blank=True)
    can_borrow = models.BooleanField(default=True)
    created_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "资源"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

    def get_semantic_recommendations(self, top_n=5):
        """基于 Word2Vec 的语义推荐"""
        try:
            from django.apps import apps
            app_config = apps.get_app_config('resources')
            model = getattr(app_config, 'word2vec_model', None)
        except Exception as e:
            print(f"推荐系统模型获取失败: {e}")
            model = None

        # 如果模型没加载成功，降级返回同分类下的热门资源
        if model is None:
            return Resource.objects.filter(category=self.category, is_deleted=False).exclude(id=self.id).order_by(
                '-views')[:top_n]

        # 1. 向量化当前资源名称
        def text_to_vec(text):
            try:
                # 使用 jieba 分词并过滤掉不在模型里的词
                words = [w for w in jieba.lcut(text) if w in model]
                if not words:
                    return None
                return np.mean([model[w] for w in words], axis=0)
            except:
                return None

        # 【重点修改在这里】：合并标题和描述
        # 使用 self.name 和 self.description 拼接后再计算向量
        source_text = f"{self.name} {self.description or ''}"
        v1 = text_to_vec(source_text)
        # 2. 如果当前资源无法向量化，返回同分类保底
        if v1 is None:
            return Resource.objects.filter(category=self.category, is_deleted=False).exclude(id=self.id)[:top_n]

        # 3. 获取待匹配池
        candidates = Resource.objects.filter(is_deleted=False).exclude(id=self.id)

        scored_results = []
        for item in candidates:
            v2 = text_to_vec(item.name)
            if v2 is not None:
                # 余弦相似度计算
                norm_product = np.linalg.norm(v1) * np.linalg.norm(v2)
                if norm_product > 0:
                    sim = np.dot(v1, v2) / (norm_product + 1e-9)
                    scored_results.append((item, sim))

        # 4. 排序
        scored_results.sort(key=lambda x: x[1], reverse=True)
        return [res[0] for res in scored_results[:top_n]]
