<template>
  <div class="resource-center">
    <!-- 顶部导航栏 (复用现有组件) -->
    <HeaderNav />

    <div class="page-container">
      <!-- ? 顶部搜索区域 -->
      <div class="search-section">
        <div class="search-box">
          <el-input
            v-model="keyword"
            placeholder="搜索资源名称、描述、上传者..."
            size="large"
            clearable
            class="main-search-input"
            @keyup.enter="onSearch"
          >
            <template #append>
              <el-button :icon="Search" @click="onSearch" />
            </template>
          </el-input>
        </div>
        
        <!-- 热门搜索 (可选，根据图片预留位置) -->
        <div class="hot-tags">
          <span>热门搜索：</span>
          <span class="tag">期末复习资料</span>
          <span class="tag">考研辅导</span>
          <span class="tag">毕业设计</span>
          <span class="tag">高等数学</span>
        </div>
      </div>

      <!-- ? 分类标签栏 (新样式) -->
      <div class="category-tabs-container">
        <div class="category-tabs">
          <div 
            class="tab-item" 
            :class="{ active: category === '' }"
            @click="handleCategoryChange('')"
          >
            全部资源
          </div>
          <div 
            v-for="item in categoryOptions" 
            :key="String(item.id)"
            class="tab-item"
            :class="{ active: category === String(item.id) }"
            @click="handleCategoryChange(String(item.id))"
          >
            {{ item.name }}
          </div>
        </div>
        <div class="resource-count" v-if="total > 0">
          {{ total }} 个资源
        </div>
      </div>

      <!-- ? 资源列表展示 (Card Grid) -->
      <el-skeleton :loading="loading" animated>
        <template #template>
          <div class="grid">
            <div v-for="n in 8" :key="n" class="skeleton-card">
              <el-skeleton-item variant="image" class="skeleton-image" />
              <div class="skeleton-body">
                <el-skeleton-item variant="h3" style="width: 50%" />
                <el-skeleton-item variant="text" style="width: 80%" />
                <el-skeleton-item variant="button" style="width: 100%; margin-top: 10px;" />
              </div>
            </div>
          </div>
        </template>

        <template #default>
          <div v-if="resources.length" class="grid">
            <div
              v-for="resource in resources"
              :key="resource.id"
              class="new-resource-card"
            >
              <!-- 封面图片区域 (大图模式) -->
              <div class="card-cover-area" @click="goDetail(resource.id)">
                <el-image :src="resource.image" :alt="resource.name" fit="cover" class="resource-cover">
                  <template #error>
                    <div class="cover-placeholder">
                      <el-icon :size="48" color="#909399"><Picture /></el-icon>
                    </div>
                  </template>
                </el-image>
                <div class="file-type-badge">{{ resource.category }}</div>
              </div>
              
              <div class="card-main">
                <!-- 内容区域 -->
                <div class="card-info">
                  <h3 class="resource-name" :title="resource.name" @click="goDetail(resource.id)">{{ resource.name }}</h3>
                  
                  <div class="meta-row">
                    <div class="meta-item">
                      <el-avatar :size="16" :src="''" :icon="User" class="meta-avatar" />
                      <span class="meta-text">{{ resource.unit || '未知单位' }}</span>
                    </div>
                  </div>
                  <div class="meta-row date-row">
                     <el-icon><Calendar /></el-icon>
                     <span class="meta-text">{{ formatDate(resource.createTime) }}</span>
                  </div>

                  <div class="stats-row">
                    <div class="stat-item" title="浏览量">
                      <el-icon><View /></el-icon>
                      <span>{{ resource.views || 0 }}</span>
                    </div>
                    <div class="stat-item" title="收藏">
                      <el-icon><Star /></el-icon>
                      <span>{{ Math.floor(Math.random() * 100) }}</span>
                    </div>
                    <div class="stat-item" title="分享">
                      <el-icon><Share /></el-icon>
                      <span>{{ Math.floor(Math.random() * 50) }}</span>
                    </div>
                  </div>
                </div>

                <!-- 底部按钮区域 -->
                <div class="card-actions">
                  <el-button type="primary" class="main-action-btn" @click="goDetail(resource.id)">
                    查看详情
                  </el-button>
                  <div class="sub-actions">
                    <el-button 
                      :type="resource.is_favorited ? 'warning' : 'default'"
                      circle 
                      size="small"
                      @click="(e: Event) => handleFavorite(resource, e)"
                    >
                      <el-icon><component :is="resource.is_favorited ? 'StarFilled' : 'Star'" /></el-icon>
                    </el-button>
                    <el-button 
                      :type="resource.is_liked ? 'danger' : 'default'"
                      circle 
                      size="small"
                      @click="(e: Event) => handleLike(resource, e)"
                    >
                      <el-icon><IconLike /></el-icon>
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <el-empty v-else description="暂无资源" :image-size="120" />
        </template>
      </el-skeleton>

      <!-- ? 分页 -->
      <div v-if="total > 0" class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[8, 16, 24, 32]"
          background
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="fetchResources"
          @size-change="handleSizeChange"
        />
      </div>
    </div>
    
    <PageFooter />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  Picture, 
  Search, 
  User, 
  Calendar, 
  View, 
  Star, 
  Share
} from '@element-plus/icons-vue'

// 手动定义 IconLike，防止 element-plus 导出问题
import { defineComponent, h } from 'vue'
const IconLike = defineComponent({
  render() {
    return h('svg', {
      viewBox: "0 0 1024 1024",
      xmlns: "http://www.w3.org/2000/svg",
      width: "1em",
      height: "1em"
    }, [
      h('path', {
        fill: "currentColor",
        d: "M885.9 533.7c16.8-22.6 26.1-50.5 26.1-78.4 0-71.1-57.9-128.9-129-128.9h-172c7.6-18.7 13.5-39.7 17.2-63 8.8-55.7 1-115-22.3-167-17-38.1-46.6-67.7-84.7-84.7-18.9-8.5-40-12.7-62.1-12.7-32.3 0-61.6 8.7-86 23.9-20.7 12.9-36.6 30.6-45.9 51.5-12.3 27.6-14.8 62.7-7 100.8 7.3 35.8 24.5 73.7 49.3 112.5l-3.3 4.2c-35.9 45.4-78.5 91.8-125.7 137.9-11.8 11.5-23.7 22.8-35.8 33.7l-4.5 4.1H144c-17.7 0-32 14.3-32 32v360c0 17.7 14.3 32 32 32h601.3c9.2 0 16.9-1.8 23.3-5.4 12.2-6.9 20.9-19.1 23.2-34.6l59.4-386c1.9-12.6 34.7-228.8 34.7-229.8zM200 857V566c14.6-12.4 29.1-25.3 43.3-38.8 63.6-60.5 113.8-118.8 152.9-176.4l20.7-30.6-15.6-32.8c-15.8-33.3-25.7-66-29.3-96.9-3.2-27.1-1.3-48.6 5.8-64.6 1.4-3.1 3-5.7 4.6-8.2 2-3 4.8-5.3 8.3-6.9 7.8-3.5 17.8-5.3 29.2-5.3 16.5 0 31.5 5.2 43.6 14.9 11 8.8 19.3 20.8 24.3 35 15.1 43.1 16.2 90.5 3.3 135.8-7.8 27.2-21.4 51.2-40.4 71.3l-20.6 21.8v29.5h278c35.8 0 65 29.2 65 65 0 13.9-4.3 26.8-11.7 37.6l-20.5 29.8v3.9l.4 4c0 1 .1 1.9.1 2.9 0 35.8-29.2 65-65 65h-4.3l-19.3 29.1c-6.8 10.3-17.6 17.4-29.6 19.5-4.1.7-8.2 1.1-12.4 1.1H200z"
      })
    ])
  }
})

import HeaderNav from '@/components/home/HeaderNav.vue'
import PageFooter from '@/components/home/PageFooter.vue'
import { getResourceCategories, getResourceCenterList, type Category, type Resource } from '@/api/resource'
import { toggleFavorite, toggleLike } from '@/api/interaction'

const router = useRouter()
const route = useRoute()

// 状态定义
const keyword = ref('')
const category = ref('')
const page = ref(1)
const pageSize = ref(8) // Default to 8 per page to match backend
const total = ref(0)
const loading = ref(false)

const resources = ref<Resource[]>([])
const categoryOptions = ref<Category[]>([])

// 格式化日期
const formatDate = (dateStr: string) => {
  if (!dateStr) return '';
  return dateStr.split('T')[0];
}

// 路由同步
const syncRouteQuery = async () => {
  const query: Record<string, string | undefined> = {
    keyword: keyword.value || undefined,
    category_id: category.value || undefined,
    page: page.value !== 1 ? String(page.value) : undefined,
    page_size: String(pageSize.value),
  }
  await router.replace({ name: 'resource-center', query })
}

// 获取资源列表
const fetchResources = async () => {
  loading.value = true
  try {
    const data = await getResourceCenterList({
      keyword: keyword.value,
      category: category.value || undefined,
      page: page.value,
      pageSize: pageSize.value,
    })
    resources.value = data.results
    total.value = data.count
    await syncRouteQuery()
  } catch (e) {
    const message = e instanceof Error ? e.message : '获取资源列表失败'
    ElMessage.error(message)
  } finally {
    loading.value = false
  }
}

const handleSizeChange = () => {
  page.value = 1
  fetchResources()
}

// 获取分类列表
const fetchCategories = async () => {
  try {
    categoryOptions.value = await getResourceCategories()
  } catch (e) {
    console.error('Failed to fetch categories', e)
  }
}

// 搜索事件
const onSearch = () => {
  page.value = 1
  fetchResources()
}

// 切换分类
const handleCategoryChange = (catId: string) => {
  category.value = catId
  page.value = 1
  fetchResources()
}

// 跳转详情
const goDetail = (id: string | number) => {
  router.push(`/resources/${id}`)
}

const handleLike = async (item: Resource, e: Event) => {
  e.stopPropagation()
  try {
    const res = await toggleLike(item.id)
    if (res.status) {
      item.is_liked = res.action === 'like'
      ElMessage.success(res.msg)
    }
  } catch {
    ElMessage.error('操作失败，请先登录')
  }
}

const handleFavorite = async (item: Resource, e: Event) => {
  e.stopPropagation()
  try {
    const res = await toggleFavorite(item.id)
    if (res.status) {
      item.is_favorited = res.action === 'favorite'
      ElMessage.success(res.msg)
    }
  } catch {
    ElMessage.error('操作失败，请先登录')
  }
}

// 初始化
onMounted(async () => {
  // 从路由初始化参数
  if (route.query.keyword) keyword.value = route.query.keyword as string
  if (route.query.category_id) category.value = route.query.category_id as string
  if (route.query.page) page.value = Number(route.query.page)
  // Ensure pageSize is at least 8 to match backend config
  if (route.query.page_size) {
    const querySize = Number(route.query.page_size)
    pageSize.value = querySize >= 8 ? querySize : 8
  } else {
    pageSize.value = 8
  }

  await fetchCategories()
  await fetchResources()
})
</script>

<style scoped>
.resource-center {
  min-height: 100vh;
  background-color: #f0f2f5;
  display: flex;
  flex-direction: column;
  padding-top: 64px; /* Add padding to prevent header overlap */
}

.page-container {
  flex: 1;
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  padding: 20px 24px;
}

/* 顶部搜索区域 */
.search-section {
  background: #fff;
  padding: 24px;
  border-radius: 4px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.search-box {
  max-width: 800px;
  margin: 0 auto;
}

.main-search-input :deep(.el-input__wrapper) {
  border-radius: 20px 0 0 20px;
  padding-left: 20px;
}
.main-search-input :deep(.el-input-group__append) {
  border-radius: 0 20px 20px 0;
  background-color: #409EFF;
  color: white;
  border-color: #409EFF;
}

.hot-tags {
  max-width: 800px;
  margin: 16px auto 0;
  font-size: 13px;
  color: #666;
}

.hot-tags .tag {
  margin-left: 12px;
  color: #409EFF;
  cursor: pointer;
  background: #ecf5ff;
  padding: 2px 8px;
  border-radius: 4px;
}

/* 分类标签栏 */
.category-tabs-container {
  background: #fff;
  padding: 0 24px;
  border-radius: 4px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.category-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 30px;
}

.tab-item {
  padding: 16px 0;
  cursor: pointer;
  font-size: 15px;
  color: #606266;
  position: relative;
  transition: color 0.3s;
}

.tab-item:hover {
  color: #409EFF;
}

.tab-item.active {
  color: #409EFF;
  font-weight: 500;
}

.tab-item.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 2px;
  background-color: #409EFF;
}

.resource-count {
  color: #909399;
  font-size: 13px;
}

/* 资源列表 Grid */
.grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  margin-bottom: 40px;
}

@media (max-width: 1024px) {
  .grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .grid {
    grid-template-columns: 1fr;
  }
}

/* 新版资源卡片 */
.new-resource-card {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  position: relative;
  border: 1px solid #ebeef5;
}

.new-resource-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}

.card-cover-area {
  width: 100%;
  height: 180px; /* 大图区域 */
  position: relative;
  overflow: hidden;
  cursor: pointer;
  background-color: #f5f7fa;
}

.resource-cover {
  width: 100%;
  height: 100%;
  transition: transform 0.5s ease;
}

.card-cover-area:hover .resource-cover {
  transform: scale(1.05);
}

.cover-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f0f2f5;
}

.file-type-badge {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: rgba(0, 0, 0, 0.65);
  color: #fff;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  backdrop-filter: blur(4px);
}

.card-main {
  padding: 16px;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.card-info {
  width: 100%;
  margin-bottom: 16px;
}

.resource-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  cursor: pointer;
}

.resource-name:hover {
  color: #409EFF;
}

.meta-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  color: #909399;
  font-size: 13px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.date-row {
  margin-bottom: 12px;
}

.stats-row {
  display: flex;
  justify-content: space-between; /* Changed to between */
  border-top: 1px solid #ebeef5;
  padding-top: 12px;
  color: #909399;
  font-size: 12px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 底部按钮 */
.card-actions {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: auto; /* Push to bottom */
}

.main-action-btn {
  width: 100%;
  border-radius: 20px;
  font-weight: 500;
}

.sub-actions {
  display: flex;
  justify-content: space-between;
  padding: 0 4px;
}

.sub-actions .el-button {
  border: 1px solid #ebeef5;
  color: #909399;
}

.sub-actions .el-button:hover {
  color: #409EFF;
  border-color: #c6e2ff;
  background-color: #ecf5ff;
}
</style>