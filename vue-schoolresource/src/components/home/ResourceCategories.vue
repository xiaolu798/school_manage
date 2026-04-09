<template>
  <div class="resource-categories">
    <div class="section-container">
      <div class="section-header">
        <h2 class="section-title">
          <span class="title-bar"></span>
          资源分类
        </h2>
        <el-link
          type="primary"
          :underline="false"
          class="more-link"
          @click="handleViewMore"
        >
          查看更多 >
        </el-link>
      </div>

      <div class="categories-grid">
        <div
          v-for="category in displayCategories"
          :key="category.id"
          class="category-card"
          role="button"
          tabindex="0"
          @click="handleCategoryClick(category)"
          @keyup.enter="handleCategoryClick(category)"
        >
          <div class="category-icon">
            <el-icon :size="36">
              <component :is="category.icon" />
            </el-icon>
          </div>
          <div class="category-info">
            <div class="category-name">{{ category.name }}</div>
          </div>
          <el-tag v-if="category.hasAI" size="small" type="info" class="ai-tag">
            AI 识别
          </el-tag>
          <div class="bg-decoration" :style="{ background: category.bgColor }"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { Component } from 'vue'
import { useRouter } from 'vue-router'
import {
  Reading,
  Monitor,
  OfficeBuilding,
  Collection,
} from '@element-plus/icons-vue'

// 临时定义接口，待后端提供正式 API 后替换
interface Category {
  id: string | number
  name: string
  hasAI?: boolean
}

// 模拟 API 调用，实际使用时替换为真实请求
const getResourceCategories = async (): Promise<Category[]> => {
  // TODO: 后端就绪后改为真实请求
  return Promise.resolve([])
}

interface CategoryItem {
  id: string | number
  name: string
  icon: Component
  hasAI?: boolean
  bgColor?: string
}

const router = useRouter()

const fallbackCategories: CategoryItem[] = [
  { 
    id: 'book', 
    name: '书籍资料', 
    icon: Reading, 
    hasAI: true,
    bgColor: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 99%, #fecfef 100%)'
  },
  { 
    id: 'electronics', 
    name: '电子产品', 
    icon: Monitor,
    bgColor: 'linear-gradient(120deg, #a1c4fd 0%, #c2e9fb 100%)'
  },
  { 
    id: 'facilities', 
    name: '公共设施', 
    icon: OfficeBuilding,
    bgColor: 'linear-gradient(120deg, #84fab0 0%, #8fd3f4 100%)'
  },
  { 
    id: 'other', 
    name: '其他设施', 
    icon: Collection,
    bgColor: 'linear-gradient(120deg, #fccb90 0%, #d57eeb 100%)'
  },
]

const iconMap: Record<string, Component> = {
  book: Reading,
  electronics: Monitor,
  facilities: OfficeBuilding,
  other: Collection,
}

const categories = ref<Category[]>([])

const displayCategories = computed<CategoryItem[]>(() => {
  if (!categories.value.length) return fallbackCategories
  return categories.value.map((item: Category) => ({
    id: item.id,
    name: item.name,
    icon: iconMap[String(item.id)] || Collection,
    hasAI: item.hasAI,
    bgColor: 'linear-gradient(120deg, #e0c3fc 0%, #8ec5fc 100%)' // Default gradient for fetched categories
  }))
})

const handleCategoryClick = (category: CategoryItem) => {
  router.push({ name: 'resource-center', query: { category_id: String(category.id) } })
}

const handleViewMore = () => {
  router.push({ name: 'resource-center' })
}

const fetchCategories = async () => {
  try {
    categories.value = await getResourceCategories()
  } catch {
    categories.value = []
  }
}

onMounted(async () => {
  await fetchCategories()
})
</script>

<style scoped>
.resource-categories {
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

.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 24px;
}

.category-card {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  overflow: hidden;
  height: 120px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border: none;
}

.category-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.category-icon {
  position: relative;
  z-index: 2;
  color: #fff;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(5px);
  border-radius: 12px;
}

.category-info {
  position: relative;
  z-index: 2;
}

.category-name {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  text-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.bg-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1;
  transition: transform 0.5s;
}

.category-card:hover .bg-decoration {
  transform: scale(1.1);
}

.ai-tag {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 2;
  color: #fff;
  border-color: rgba(255,255,255,0.3);
  background: rgba(0,0,0,0.2);
}

@media (max-width: 768px) {
  .categories-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }

  .category-card {
    padding: 24px 16px;
  }

  .category-icon {
    font-size: 36px !important;
  }
}
</style>
