from rest_framework.views import APIView
from rest_framework.response import Response
from resources.models import Resource
from .engine import DjangoCFEngine
from .serializers import SmartRecommendSerializer


class SmartRecommendationView(APIView):
    """
    智能推荐视图：展示8个，且不与上方4个热门资源重复
    """

    def get(self, request):
        user = request.user
        count_needed = 8  # 智能推荐显示8个

        # 1. 获取上方已经显示的 4 个热门资源 ID
        # 这一步是为了去重，保证下方推荐的内容更有新鲜感
        hot_ids = list(Resource.objects.filter(is_deleted=False)
                       .order_by('-views')[:4]  # 对应你页面上方的4个位置
                       .values_list('id', flat=True))

        # 默认兜底：排除掉那4个热门后的次热门资源
        default_qs = Resource.objects.filter(is_deleted=False) \
                         .exclude(id__in=hot_ids) \
                         .order_by('-views')[:count_needed]

        if not user or not user.is_authenticated:
            serializer = SmartRecommendSerializer(default_qs, many=True)
            return Response(serializer.data)

        engine = DjangoCFEngine(k=5)
        try:
            if engine.prepare_data():
                # 算法多算一些（比如15个），过滤掉重复的 4 个热门后，通常还剩下很多
                rec_ids = engine.recommend(user.id, top_n=15)

                # 【核心去重】过滤掉上方已有的 4 个 ID
                unique_rec_ids = [rid for rid in rec_ids if rid not in hot_ids]

                if unique_rec_ids:
                    # 选出前 8 个推荐资源
                    final_rec_ids = unique_rec_ids[:count_needed]
                    rec_resources = list(Resource.objects.filter(id__in=final_rec_ids))
                    # 保持算法排序
                    rec_resources.sort(key=lambda x: final_rec_ids.index(x.id))

                    # 如果算法推荐的不够 8 个，用剩余资源补齐
                    if len(rec_resources) < count_needed:
                        already_shown = hot_ids + [r.id for r in rec_resources]
                        gap = count_needed - len(rec_resources)
                        extra = Resource.objects.filter(is_deleted=False) \
                                    .exclude(id__in=already_shown) \
                                    .order_by('-views')[:gap]
                        rec_resources.extend(list(extra))

                    final_resources = rec_resources[:count_needed]
                else:
                    final_resources = default_qs
            else:
                final_resources = default_qs
        except Exception as e:
            print(f"推荐系统计算异常: {e}")
            final_resources = default_qs

        serializer = SmartRecommendSerializer(final_resources, many=True)
        return Response(serializer.data)
