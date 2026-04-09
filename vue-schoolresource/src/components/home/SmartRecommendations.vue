<template>
  <div class="smart-recommendations-container">
    <h2 class="section-title">
      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="title-icon">
        <path fill-rule="evenodd" d="M9.315 7.584C12.195 3.883 16.695 1.5 21.75 1.5c.552 0 1 .448 1 1.007v4.502c0 .559-.448 1.007-1 1.007-5.055 0-9.555 2.383-12.435 6.084a1.125 1.125 0 01-1.569-1.569c2.88-3.701 7.38-6.084 12.435-6.084V3.007c-4.605 0-8.657 2.055-11.423 5.402a.75.75 0 01-1.214-.865zM2.25 22.5c-.552 0-1-.448-1-1.007v-4.502c0-.559.448-1.007 1-1.007 5.055 0 9.555-2.383 12.435-6.084a1.125 1.125 0 011.569 1.569C13.374 16.117 8.874 18.5 3.825 18.5v2.493c4.605 0 8.657-2.055 11.423-5.402a.75.75 0 011.214.865C13.685 20.117 9.185 22.5 4.125 22.5H2.25z" clip-rule="evenodd" />
      </svg>
      智能推荐
    </h2>
    <div v-if="loading" class="loading-state">
      <p>正在加载推荐...</p>
    </div>
    <div v-else-if="error" class="error-state">
      <p>加载推荐失败，请稍后再试。</p>
    </div>
    <div v-else class="recommendations-grid">
      <router-link
        v-for="item in recommendations"
        :key="item.id"
        :to="`/resources/${item.id}`"
        class="recommendation-card"
      >
        <div class="card-image-container">
          <img :src="item.image" :alt="item.name" class="card-image" />
          <div class="image-overlay">
            <div class="overlay-info">
              <span class="info-item">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="icon">
                  <path d="M12 15a3 3 0 100-6 3 3 0 000 6z" />
                  <path fill-rule="evenodd" d="M1.323 11.447C2.811 6.976 7.028 3.75 12.001 3.75c4.97 0 9.185 3.223 10.675 7.69.12.362.12.752 0 1.113-1.487 4.471-5.705 7.697-10.677 7.697-4.97 0-9.186-3.223-10.675-7.69a.75.75 0 010-1.113zM12.001 18C7.858 18 4.27 15.365 3.115 12c1.157-3.365 4.743-6 8.885-6s7.728 2.635 8.885 6c-1.157 3.365-4.743 6-8.885 6z" clip-rule="evenodd" />
                </svg>
                {{ item.views }}
              </span>
              <span class="info-item">{{ item.category_name }}</span>
            </div>
          </div>
        </div>
        <div class="card-content">
          <h3 class="item-name" :title="item.name">{{ item.name }}</h3>
          <span :class="['borrow-status', item.can_borrow ? 'available' : 'unavailable']">
            {{ item.can_borrow ? '可借' : '不可借' }}
          </span>
        </div>
      </router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getSmartRecommendations, type RecommendedResource } from '@/api/recommend'

const recommendations = ref<RecommendedResource[]>([])
const loading = ref(true)
const error = ref(false)

onMounted(async () => {
  try {
    const response = await getSmartRecommendations()
    recommendations.value = response.slice(0, 8)
  } catch (err) {
    console.error('Failed to fetch smart recommendations:', err)
    error.value = true
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.smart-recommendations-container {
  margin-top: 40px;
  padding: 0 20px;
}

.section-title {
  display: flex;
  align-items: center;
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 20px;
  color: #333;
}

.title-icon {
  width: 28px;
  height: 28px;
  margin-right: 10px;
  color: #00a1d6;
}

.recommendations-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.recommendation-card {
  background-color: #fff;
  border-radius: 8px;
  overflow: hidden;
  text-decoration: none;
  color: inherit;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  display: flex;
  flex-direction: column;
}

.recommendation-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
}

.card-image-container {
  position: relative;
  width: 100%;
  padding-top: 60%; /* Aspect ratio 5:3 */
}

.card-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.recommendation-card:hover .card-image {
  transform: scale(1.05);
}

.image-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 50%;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.6), transparent);
  display: flex;
  align-items: flex-end;
  padding: 8px 10px;
  color: white;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.recommendation-card:hover .image-overlay {
  opacity: 1;
}

.overlay-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  font-size: 12px;
  font-weight: 500;
}

.info-item {
  display: flex;
  align-items: center;
}

.overlay-info .icon {
  width: 14px;
  height: 14px;
  margin-right: 4px;
}

.card-content {
  padding: 12px;
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.item-name {
  font-size: 15px;
  font-weight: 500;
  margin: 0 0 8px 0;
  line-height: 1.4;
  color: #18191c;
  
  /* Clamp text to 2 lines */
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
  min-height: 42px; /* 15px * 1.4 * 2 lines */
}

.borrow-status {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  align-self: flex-start;
}

.borrow-status.available {
  background-color: #e0f8e0;
  color: #34a853;
}

.borrow-status.unavailable {
  background-color: #f8e0e0;
  color: #ea4335;
}

.loading-state, .error-state {
  text-align: center;
  padding: 40px;
  color: #666;
  grid-column: 1 / -1;
}
</style>
