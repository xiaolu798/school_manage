<template>
  <div class="banner-search">
    <div class="banner-content">
      <h1 class="banner-title">探索校园共享资源</h1>
      <p class="banner-subtitle">快速查找书籍、实验设备、电子产品等校园资源</p>

      <!-- 搜索区域 -->
      <div class="search-section">
        <el-input
          v-model="searchKeyword"
          placeholder="请输入资源名称或关键词"
          size="large"
          class="search-input"
          clearable
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-select
          v-model="selectedCategory"
          placeholder="资源类型"
          size="large"
          class="category-select"
          style="width: 160px"
        >
          <el-option label="全部" value="all" />
          <el-option label="书籍" value="book" />
          <el-option label="实验设备" value="equipment" />
          <el-option label="电子产品" value="electronics" />
          <el-option label="其他" value="other" />
        </el-select>

        <el-button type="primary" size="large" :icon="Search" @click="handleSearch">
          搜索
        </el-button>
      </div>

      <!-- 热门搜索标签 -->
      <div class="hot-search-tags">
        <span class="tags-label">热门搜索：</span>
        <el-tag
          v-for="tag in hotSearchTags"
          :key="tag"
          class="hot-tag"
          effect="plain"
          @click="handleTagClick(tag)"
        >
          {{ tag }}
        </el-tag>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const searchKeyword = ref('')
const selectedCategory = ref('all')

const hotSearchTags = [
  '数据结构教材',
  '单反相机',
  '电子实验箱',
  '高等数学',
  '大学英语',
  '毕业设计',
]

const handleSearch = () => {
  router.push({
    name: 'resource-center',
    query: {
      keyword: searchKeyword.value || undefined,
      category_id: selectedCategory.value === 'all' ? undefined : selectedCategory.value,
    },
  })
}

const handleTagClick = (tag: string) => {
  searchKeyword.value = tag
  handleSearch()
}
</script>

<style scoped>
.banner-search {
  margin-top: 64px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 40%, #43e97b 100%);
  padding: 80px 24px 60px;
  position: relative;
  overflow: hidden;
}

.banner-search::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: radial-gradient(circle at 20% 50%, rgba(255, 255, 255, 0.15) 0%, transparent 50%),
    radial-gradient(circle at 80% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
  opacity: 0.6;
}

.banner-content {
  max-width: 1200px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

.banner-title {
  font-size: 42px;
  font-weight: 700;
  color: #fff;
  text-align: center;
  margin: 0 0 16px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.banner-subtitle {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.95);
  text-align: center;
  margin: 0 0 40px;
}

.search-section {
  display: flex;
  gap: 12px;
  max-width: 900px;
  margin: 0 auto 24px;
  align-items: center;
}

.search-input {
  flex: 1;
}

.hot-search-tags {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 12px;
  max-width: 900px;
  margin: 0 auto;
}

.tags-label {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
}

.hot-tag {
  cursor: pointer;
  transition: all 0.3s;
  background-color: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.3);
  color: #fff;
}

.hot-tag:hover {
  background-color: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
}

@media (max-width: 768px) {
  .banner-title {
    font-size: 28px;
  }

  .banner-subtitle {
    font-size: 16px;
  }

  .search-section {
    flex-direction: column;
  }

  .category-select {
    width: 100% !important;
  }
}
</style>