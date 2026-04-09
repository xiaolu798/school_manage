<template>
  <div class="latest-resources">
    <div class="section-container">
      <div class="section-header">
        <h2 class="section-title">
          <span class="title-bar"></span>
          最新资源
        </h2>
        <el-link type="primary" :underline="false" class="more-link">
          查看更多 >
        </el-link>
      </div>

      <div class="resources-grid">
        <div
          v-for="resource in latestResources"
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
                {{ resource.category }}
              </el-tag>
              <span class="department">{{ resource.unit }}</span>
            </div>
            <div class="resource-stats">
              <span class="stat-item">
                <el-icon><View /></el-icon>
                {{ resource.views || 0 }}
              </span>
              <span class="stat-item">
                <el-icon><Star /></el-icon>
                {{ 0 }}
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
import { getLatestResources, type Resource } from '@/api/resource'

const router = useRouter()
const latestResources = ref<Resource[]>([])

const fetchResources = async () => {
  try {
    latestResources.value = await getLatestResources()
  } catch (error) {
    console.error('Failed to fetch latest resources:', error)
  }
}

onMounted(() => {
  fetchResources()
})

const getStatusType = (status: string) => {
  const statusMap: Record<string, 'success' | 'warning' | 'danger' | 'info'> = {
    '可借': 'success',
    '已借出': 'warning',
    '审核中': 'info',
    '不可借': 'danger' // Added to match other components
  }
  return statusMap[status] || 'info'
}

const handleResourceClick = (resource: Resource) => {
  router.push(`/resources/${resource.id}`)
}
</script>

<style scoped>
.latest-resources {
  padding: 40px 24px;
  background-color: #f5f7fa;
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
  margin-bottom: 12px;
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