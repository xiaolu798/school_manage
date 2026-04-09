<template>
  <div class="recommend-resources">
    <div class="section-container">
      <div class="section-header">
        <h2 class="section-title">
          <span class="title-bar"></span>
          智能推荐
        </h2>
      </div>

      <div class="recommend-prompt">
        <el-icon class="prompt-icon"><MagicStick /></el-icon>
        <p class="prompt-text">
          根据你的浏览和借用记录，为你推荐以下资源
        </p>
      </div>

      <!-- 预留推荐资源展示区域 -->
      <div class="recommend-placeholder">
        <el-empty description="暂无推荐资源" :image-size="120">
          <template #description>
            <p style="color: #909399; margin-top: 16px">
              推荐算法接口预留位置
              <br />
              <span style="font-size: 12px; color: #c0c4cc">
                TODO: 对接深度学习推荐算法 API
              </span>
            </p>
          </template>
        </el-empty>
      </div>

      <!-- 接口说明注释 -->
      <!--
        API 接口预留说明：
        1. 推荐接口：GET /api/v1/resources/recommendations/
        2. 请求参数：
           - user_id: 用户ID
           - limit: 推荐数量（默认10）
           - algorithm: 推荐算法类型（collaborative_filtering / content_based / deep_learning）
        3. 返回数据结构：
           {
             "code": 200,
             "data": {
               "recommendations": [
                 {
                   "id": "string",
                   "name": "string",
                   "type": "string",
                   "score": "float",  // 推荐分数
                   "reason": "string"  // 推荐理由
                 }
               ]
             }
           }
      -->
    </div>
  </div>
</template>

<script setup lang="ts">
import { MagicStick } from '@element-plus/icons-vue'

// TODO: 后续对接推荐接口
// import { getRecommendations } from '@/api/resource'
//
// const recommendResources = ref([])
//
// const fetchRecommendations = async () => {
//   try {
//     const response = await getRecommendations({
//       user_id: currentUser.value.id,
//       limit: 10,
//       algorithm: 'deep_learning'
//     })
//     recommendResources.value = response.data.recommendations
//   } catch (error) {
//     console.error('获取推荐资源失败:', error)
//   }
// }
//
// onMounted(() => {
//   fetchRecommendations()
// })
</script>

<style scoped>
.recommend-resources {
  padding: 40px 24px;
  background-color: #f5f7fa;
}

.section-container {
  max-width: 1400px;
  margin: 0 auto;
}

.section-header {
  margin-bottom: 32px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.title-bar {
  width: 4px;
  height: 24px;
  background: linear-gradient(180deg, #409eff 0%, #67c23a 100%);
  border-radius: 2px;
}

.recommend-prompt {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 24px;
  background: linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 100%);
  border-radius: 8px;
  margin-bottom: 32px;
}

.prompt-icon {
  font-size: 32px;
  color: #409eff;
}

.prompt-text {
  font-size: 16px;
  color: #303133;
  margin: 0;
  font-weight: 500;
}

.recommend-placeholder {
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
  border-radius: 8px;
  border: 2px dashed #e4e7ed;
}
</style>