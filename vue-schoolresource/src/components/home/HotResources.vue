<template>
  <div class="hot-resources">
    <div class="section-container">
      <div class="section-header">
        <h2 class="section-title">
          <span class="title-bar"></span>
          热门资源
        </h2>
        <el-link type="primary" :underline="false" class="more-link">
          查看更多 >
        </el-link>
      </div>

      <div class="resources-grid">
        <div
          v-for="resource in hotResources"
          :key="resource.id"
          class="resource-card"
          @click="handleResourceClick(resource)"
        >
          <div class="resource-image">
            <el-image
              :src="resource.image"
              :alt="resource.name"
              fit="cover"
              class="image"
            >
              <template #error>
                <div class="image-slot">
                  <el-icon><Picture /></el-icon>
                </div>
              </template>
            </el-image>
            <div class="resource-badges">
              <el-tag
                v-if="resource.isHot"
                type="danger"
                size="small"
                effect="dark"
                class="badge"
              >
                🔥 热门
              </el-tag>
              <el-tag
                v-if="resource.isRecommended"
                type="warning"
                size="small"
                effect="dark"
                class="badge"
              >
                ⭐ 推荐
              </el-tag>
            </div>
            <el-tag
              :type="getStatusType(resource.status)"
              size="small"
              class="status-tag"
            >
              {{ resource.status }}
            </el-tag>
          </div>

          <div class="resource-info">
            <h3 class="resource-name">{{ resource.name }}</h3>
            <div class="resource-meta">
              <el-tag size="small" effect="plain" class="type-tag">
                {{ resource.type }}
              </el-tag>
              <span class="department">{{ resource.department }}</span>
            </div>
            <div class="resource-recommend">
              <span class="recommend-source">{{ resource.recommendSource }}</span>
            </div>
            <div class="resource-stats">
              <span class="stat-item">
                <el-icon><View /></el-icon>
                {{ resource.views }}
              </span>
              <span class="stat-item">
                <el-icon><Star /></el-icon>
                {{ resource.borrowCount }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Picture, View, Star } from '@element-plus/icons-vue'
import { getHotResources, type Resource } from '@/api/resource'

const router = useRouter()

interface HotResource {
  id: string | number
  name: string
  type: string
  department: string
  status: string
  views: number
  borrowCount: number
  image: string
  isHot?: boolean
  isRecommended?: boolean
  recommendSource?: string
}

// 热门资源列表
const hotResources = ref<HotResource[]>([])

const fetchHotResources = async () => {
  try {
    const data = await getHotResources()
    hotResources.value = data.map((item: Resource) => ({
      id: item.id,
      name: item.name,
      type: item.category,
      department: item.unit || '未知学院',
      status: item.status,
      views: item.views || 0,
      borrowCount: 0, // 暂无数据
      image: item.image,
      isHot: true,
      recommendSource: '热门榜单'
    }))
  } catch (error) {
    console.error('获取热门资源失败:', error)
  }
}

onMounted(() => {
  fetchHotResources()
})

const getStatusType = (status: string) => {
  const statusMap: Record<string, 'success' | 'warning' | 'danger' | 'info'> = {
    '可借': 'success',
    '已借出': 'warning',
    '审核中': 'info',
    '不可借': 'danger'
  }
  return statusMap[status] || 'info'
}

const handleResourceClick = (resource: HotResource) => {
  router.push(`/resources/${resource.id}`)
}

</script>

<style scoped>
.hot-resources {
  padding: 40px 24px;
  background-color: #fff;
}

.section-container {
  max-width: 1400px;
  margin: 0 auto;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.more-link {
  font-size: 14px;
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

.resource-card {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.resource-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  transform: translateY(-4px);
}

.resource-image {
  position: relative;
  width: 100%;
  height: 180px;
  overflow: hidden;
}

.image {
  width: 100%;
  height: 100%;
}

.image-slot {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 100%;
  background: #f5f7fa;
  color: #909399;
  font-size: 30px;
}

.resource-badges {
  position: absolute;
  top: 8px;
  left: 8px;
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.badge {
  font-size: 12px;
}

.status-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.resource-info {
  padding: 16px;
}

.resource-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.resource-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.type-tag {
  flex-shrink: 0;
}

.department {
  font-size: 14px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.resource-recommend {
  margin-bottom: 12px;
}

.recommend-source {
  font-size: 12px;
  color: #909399;
  padding: 2px 8px;
  background: #f5f7fa;
  border-radius: 4px;
}

.resource-stats {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #606266;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

@media (max-width: 768px) {
  .resources-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }
}
</style>