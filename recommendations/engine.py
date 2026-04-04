import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from scipy.spatial.distance import cosine
from recommendations.models import UserAction
from resources.models import Resource


def sim(x, y, metric='cos'):
    """相似度计算：处理全0向量导致的报错"""
    if np.all(x == 0) or np.all(y == 0):
        return 0
    if metric == 'cos':
        return 1 - cosine(x, y)
    else:
        # pearsonr 返回 (correlation, p-value)
        r, _ = pearsonr(x, y)
        return r if not np.isnan(r) else 0


class DjangoCFEngine:
    """
    针对毕设优化的适配版：基于物品的协同过滤
    """

    def __init__(self, k=5):
        self.K = k  # 近邻数量
        self.items_list = []  # 记录矩阵列对应的资源ID
        self.user_item_matrix = None
        self.sim_matrix = None

    def prepare_data(self):
        """核心：将数据库流水账转为矩阵"""
        # 1. 获取所有行为
        actions = UserAction.objects.all().values('user_id', 'resource_id', 'score')
        if not actions.exists():
            return False

        df = pd.DataFrame(list(actions))

        # 2. 构建透视表 (行:用户, 列:资源)
        pivot = df.pivot_table(index='user_id', columns='resource_id', values='score').fillna(0)

        self.items_list = pivot.columns.tolist()  # 记录资源ID顺序
        self.user_item_matrix = pivot.values  # 转换为 numpy 矩阵

        # 3. 计算物品相似度矩阵 (对应你代码里的 __init__ 循环)
        n_items = len(self.items_list)
        self.sim_matrix = np.zeros((n_items, n_items))

        # 这里为了演示保留双重循环，毕设答辩好解释
        for i in range(n_items):
            for j in range(i, n_items):
                s = sim(self.user_item_matrix[:, i], self.user_item_matrix[:, j])
                self.sim_matrix[i, j] = s
                self.sim_matrix[j, i] = s
        return True

    def recommend(self, user_id, top_n=10):
        """为指定用户产生推荐"""
        # 如果矩阵没初始化或用户没记录，返回空
        try:
            user_idx = list(UserAction.objects.values_list('user_id', flat=True).distinct()).index(user_id)
        except (ValueError, AttributeError):
            return []

        u_vec = self.user_item_matrix[user_idx]
        n_items = len(self.items_list)
        u_rec = np.copy(u_vec).astype(float)

        for r in range(n_items):
            if u_vec[r] == 0:  # 只预测没看过的
                # 1. 找近邻 (对应 GetKSimItemPerUser)
                sim_scores = self.sim_matrix[r]
                # 排除自己，找用户打过分的物品
                items_idx = np.argsort(sim_scores)[::-1]
                neigh_items = [i for i in items_idx if i != r and u_vec[i] > 0][:self.K]

                # 2. 计算评分 (对应 CalcRating)
                rating = 0.
                den = 0.
                for i in neigh_items:
                    rating += self.sim_matrix[r, i] * u_vec[i]
                    den += abs(self.sim_matrix[r, i])

                if den > 0:
                    u_rec[r] = rating / den
                else:
                    # 兜底：该物品的全局均分
                    item_scores = self.user_item_matrix[:, r]
                    u_rec[r] = item_scores[item_scores > 0].mean() if np.any(item_scores > 0) else 0

        # 3. 排除看过的，排好序，返回资源ID
        u_rec[u_vec > 0] = -1
        rec_indices = np.argsort(u_rec)[::-1]

        final_ids = []
        for idx in rec_indices:
            if u_rec[idx] <= 0: break
            final_ids.append(self.items_list[idx])

        return final_ids[:top_n]
