<template>
  <div class="home-container">
    <!-- 1. 顶部导航栏 -->
    <HeaderNav />

    <!-- 2. 搜索与引导区域 -->
    <BannerSearch />

    <!-- 3. 资源分类展示模块 -->
    <ResourceCategories />

    <!-- 4. 最新资源模块 -->
    <LatestResources />

    <!-- 5. 热门资源模块 -->
    <HotResources />

    <!-- 6. 智能推荐模块 -->
    <SmartRecommendations />

    <!-- 7. 页面底部 -->
    <PageFooter />
  </div>
</template>

<script setup lang="ts">
import HeaderNav from '@/components/home/HeaderNav.vue'
import BannerSearch from '@/components/home/BannerSearch.vue'
import ResourceCategories from '@/components/home/ResourceCategories.vue'
import LatestResources from '@/components/home/LatestResources.vue'
import HotResources from '@/components/home/HotResources.vue'
import SmartRecommendations from '@/components/home/SmartRecommendations.vue'
import PageFooter from '@/components/home/PageFooter.vue'
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}
</style>