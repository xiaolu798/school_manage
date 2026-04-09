<template>
  <div class="resource-detail">
    <HeaderNav />
    
    <div class="page-container">
      <!-- Left Column: Main Content -->
      <div class="left-column">
        <!-- Title & Meta Info -->
        <div class="video-info-header">
          <h1 class="video-title" :title="resource?.name">{{ resource?.name }}</h1>
          <div class="video-data">
            <span class="view-data">{{ ui.uploadTime }}：{{ formatTime(resource?.createTime) }}</span>
            <span class="view-data" v-if="resource?.views">
              <el-icon><View /></el-icon> {{ resource.views }}
            </span>
            <span class="copyright">
              <el-icon><Warning /></el-icon> 未经作者授权，禁止转载
            </span>
          </div>
        </div>

        <!-- Main Content Area (Image/Player) -->
        <div class="player-wrap" v-loading="loading">
          <el-image 
            v-if="resource"
            :src="resource.image" 
            class="resource-player-img" 
            fit="contain"
            :preview-src-list="[resource.image]"
          >
            <template #error>
              <div class="image-slot">
                <el-icon><Picture /></el-icon>
              </div>
            </template>
          </el-image>
          <el-empty v-else :description="ui.fetchFailed" />
        </div>

        <!-- Interaction Toolbar (Bilibili Style) -->
        <div class="toolbar-container" v-if="resource">
          <div class="toolbar-left">
            <div 
              class="tool-item" 
              :class="{ active: isLiked }"
              @click="handleLike"
            >
              <el-icon class="tool-icon"><IconLike /></el-icon>
              <span class="tool-text">{{ isLiked ? '已点赞' : '点赞' }}</span>
            </div>
            
            <div 
              class="tool-item" 
              :class="{ active: isFavorited }"
              @click="handleFavorite"
            >
              <el-icon class="tool-icon"><IconStar /></el-icon>
              <span class="tool-text">{{ isFavorited ? '已收藏' : '收藏' }}</span> 
            </div>

            <div class="tool-item" @click="handleShare">
              <el-icon class="tool-icon"><Share /></el-icon>
              <span class="tool-text">分享</span>
            </div>
          </div>
          
          <div class="toolbar-right">
             <el-button 
              type="primary" 
              round
              class="borrow-btn"
              :disabled="!resource.canBorrow"
              @click="handleBorrowClick"
            >
              {{ resource.canBorrow ? '申请借用' : '不可借用' }}
            </el-button>
          </div>
        </div>

        <el-divider />

        <!-- Description -->
        <div class="video-desc-container" v-if="resource">
          <div class="basic-desc-info">
             <el-tag effect="plain" size="small" class="category-tag">{{ resource.category }}</el-tag>
             <span class="desc-text">{{ resource.description || resource.name }}</span>
          </div>
        </div>
        
        <!-- Comment Section -->
        <div class="comment-container" v-if="resource">
           <ResourceComment :resource-id="resource.id" />
        </div>
      </div>

      <!-- Right Column: Sidebar -->
      <div class="right-column">
        <!-- Uploader Info -->
        <div class="uploader-card">
           <div class="up-info">
              <el-avatar :size="48" :icon="UserFilled" class="up-avatar" />
              <div class="up-text">
                 <div class="up-name">{{ resource?.unit || '管理员' }}</div>
                 <div class="up-desc">校内资源管理员</div>
              </div>
           </div>
           <el-button class="follow-btn" type="primary" plain size="small" :icon="Plus">关注</el-button>
        </div>

        <!-- Recommendations -->
        <div class="rec-list-container">
           <h3>相关推荐</h3>
           <div class="rec-list">
              <div 
                v-for="item in recommendations" 
                :key="item.id" 
                class="rec-card"
                @click="goToDetail(item.id)"
              >
                 <div class="rec-cover">
                    <el-image :src="item.image" fit="cover" class="rec-img" />
                 </div>
                 <div class="rec-info">
                    <div class="rec-title" :title="item.name">{{ item.name }}</div>
                    <div class="rec-up">{{ item.unit || 'Admin' }}</div>
                    <div class="rec-stat">
                       <el-icon><View /></el-icon> {{ item.views || 0 }}
                    </div>
                 </div>
              </div>
           </div>
        </div>
      </div>
    </div>

    <!-- Borrow Dialog -->
    <el-dialog
      v-model="dialogVisible"
      title="申请借用"
      width="500px"
      :close-on-click-modal="false"
      @close="handleDialogClose"
    >
      <el-form
        ref="applyFormRef"
        :model="applyForm"
        :rules="rules"
        label-position="top"
      >
        <el-form-item label="计划使用时间" prop="start_use_time">
           <el-date-picker
            v-model="applyForm.start_use_time"
            type="datetime"
            placeholder="选择开始使用时间"
            :disabled-date="disabledStartDate"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="预计归还时间" prop="expected_return_time">
          <el-date-picker
            v-model="applyForm.expected_return_time"
            type="datetime"
            placeholder="选择预计归还时间"
            :disabled-date="disabledReturnDate"
            :disabled="!applyForm.start_use_time"
            style="width: 100%"
          />
          <div class="form-tip" v-if="resource?.category">
            {{ resource.category }}类资源最长借用 {{ getMaxDays(resource.category) }} 天
          </div>
        </el-form-item>

        <el-form-item label="申请理由" prop="reason">
          <el-input
            v-model="applyForm.reason"
            type="textarea"
            :rows="4"
            placeholder="请输入申请理由（至少5个字符）。系统将自动审核您的理由。"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="borrowLoading" @click="submitBorrow(applyFormRef)">
            提交申请
          </el-button>
        </span>
      </template>
    </el-dialog>

    <PageFooter />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, watch, computed, defineComponent, h } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, type FormInstance } from 'element-plus'
import { 
  View, 
  Warning, 
  Picture, 
  Share, 
  UserFilled,
  Plus
} from '@element-plus/icons-vue'

// Icons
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

const IconStar = defineComponent({
  render() {
    return h('svg', {
      viewBox: "0 0 1024 1024",
      xmlns: "http://www.w3.org/2000/svg",
      width: "1em",
      height: "1em"
    }, [
      h('path', {
        fill: "currentColor",
        d: "M908.1 353.1l-253.9-36.9L540.7 86.1c-3.1-6.3-8.2-11.4-14.5-14.5-15.8-7.8-35-1.3-42.9 14.5L369.8 316.2l-253.9 36.9c-7 1-13.4 4.3-18.3 9.3-12.3 12.7-12.1 32.9.6 45.3l183.7 179.1-43.4 252.9a31.95 31.95 0 0 0 46.4 33.7L488.7 854l227.1 119.4c6.2 3.3 13.4 4.4 20.3 3.2 17.4-3 29.1-19.5 26.1-36.9l-43.4-252.9 183.7-179.1c5-4.9 8.3-11.3 9.3-18.3 2.7-17.5-9.5-33.7-27-36.3z"
      })
    ])
  }
})

import HeaderNav from '@/components/home/HeaderNav.vue'
import PageFooter from '@/components/home/PageFooter.vue'
import { getResourceDetail, type Resource } from '@/api/resource'
import { applyBorrow } from '@/api/borrow'
import { toggleFavorite, toggleLike } from '@/api/interaction'
import ResourceComment from '@/components/comment/ResourceComment.vue'

const ui = {
  uploadTime: '上传时间',
  fetchFailed: '内容加载失败',
}

const route = useRoute()
const router = useRouter()

const resource = ref<Resource | null>(null)
const recommendations = ref<Resource[]>([])
const loading = ref(false)
const isLoggedIn = computed(() => !!localStorage.getItem('token'))
const isFavorited = ref(false)
const isLiked = ref(false)

// Data fetching
const formatTime = (timeStr?: string) => {
  if (!timeStr) return '-'
  return new Date(timeStr).toLocaleString()
}

const fetchDetail = async () => {
  const id = route.params.id as string
  if (!id) return
  loading.value = true
  try {
    const res = await getResourceDetail(id)
    resource.value = res.detail
    recommendations.value = res.recommendations || []
    isFavorited.value = res.detail.is_favorited ?? false
    isLiked.value = res.detail.is_liked ?? false
  } catch (e) {
    console.error(e)
    const message = e instanceof Error ? e.message : ui.fetchFailed
    ElMessage.error(message)
  } finally {
    loading.value = false
  }
}

// Actions
const handleFavorite = async () => {
  if (!isLoggedIn.value) return router.push('/login')
  if (!resource.value) return
  try {
    const res = await toggleFavorite(resource.value.id)
    if (res.status) {
      isFavorited.value = res.action === 'favorite'
      ElMessage.success(res.msg)
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('操作失败')
  }
}

const handleLike = async () => {
  if (!isLoggedIn.value) return router.push('/login')
  if (!resource.value) return
  try {
    const res = await toggleLike(resource.value.id)
    if (res.status) {
      isLiked.value = res.action === 'like'
      ElMessage.success(res.msg)
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('操作失败')
  }
}

const handleShare = () => {
  ElMessage.success('链接已复制到剪贴板')
  // Copy logic here if needed
}

// Borrow Logic
const dialogVisible = ref(false)
const borrowLoading = ref(false)
const applyFormRef = ref<FormInstance>()
const applyForm = ref({
  reason: '',
  start_use_time: '',
  expected_return_time: ''
})

const rules = {
  start_use_time: [{ required: true, message: '请选择计划使用时间', trigger: 'change' }],
  expected_return_time: [{ required: true, message: '请选择预计归还时间', trigger: 'change' }],
  reason: [{ required: true, message: '请输入申请理由', trigger: 'blur' }, { min: 5, message: '至少5个字符', trigger: 'blur' }]
}

const handleBorrowClick = () => {
  if (!isLoggedIn.value) return router.push('/login')
  if (resource.value) dialogVisible.value = true
}

const submitBorrow = async (formEl: FormInstance | undefined) => {
  if (!formEl || !resource.value) return
  await formEl.validate(async (valid) => {
    if (valid) {
      borrowLoading.value = true
      try {
        const res = await applyBorrow({
          resource_id: resource.value!.id,
          apply_reason: applyForm.value.reason,
          start_use_time: new Date(applyForm.value.start_use_time).toISOString(),
          expected_return_time: new Date(applyForm.value.expected_return_time).toISOString()
        })
        const record = res.data
        if (record.status === 'rejected') {
          ElMessageBox.alert(record.reject_reason || '被系统驳回', '申请被拒绝', { type: 'error' })
            .then(() => router.push('/my-borrows'))
        } else {
          ElMessage.success('申请提交成功')
          dialogVisible.value = false
          router.push('/my-borrows')
        }
      } catch (e) {
        console.error(e)
        ElMessage.error('申请失败')
      } finally {
        borrowLoading.value = false
      }
    }
  })
}

const handleDialogClose = () => {
  applyFormRef.value?.resetFields()
}

// Date helpers
const getMaxDays = (cat: string) => {
  const map: Record<string, number> = { "书籍资料": 30, "电子产品": 3, "公共设施": 1 }
  return map[cat] || 7
}
const disabledStartDate = (t: Date) => t.getTime() < Date.now() - 8.64e7
const disabledReturnDate = (t: Date) => {
  if (!applyForm.value.start_use_time) return true
  const start = new Date(applyForm.value.start_use_time).getTime()
  if (t.getTime() <= start) return true
  if (resource.value?.category) {
    const max = start + getMaxDays(resource.value.category) * 24 * 3600 * 1000
    return t.getTime() > max
  }
  return false
}

const goToDetail = (id: string | number) => router.push(`/resources/${id}`)

watch(() => route.params.id, (newId) => {
  if (newId) {
    fetchDetail()
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
})

onMounted(fetchDetail)
</script>

<style scoped>
.resource-detail {
  min-height: 100vh;
  background-color: #fff; /* Bilibili uses white background mostly */
  padding-top: 64px;
}

.page-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
  display: flex;
  gap: 30px;
}

.left-column {
  flex: 1;
  min-width: 0;
}

.right-column {
  width: 350px;
  flex-shrink: 0;
}

/* Header Info */
.video-info-header {
  margin-bottom: 20px;
}

.video-title {
  font-size: 24px;
  font-weight: 500;
  color: #18191c;
  margin-bottom: 8px;
  line-height: 34px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.video-data {
  font-size: 13px;
  color: #9499a0;
  display: flex;
  align-items: center;
  gap: 16px;
}

.view-data {
  display: flex;
  align-items: center;
  gap: 4px;
}

.copyright {
  color: #fd676f;
  display: flex;
  align-items: center;
  gap: 4px;
}

/* Player/Image Area */
.player-wrap {
  width: 100%;
  height: 0;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio */
  position: relative;
  background-color: #f8f8f8;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 16px;
}

.resource-player-img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

.image-slot {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 100%;
  color: #ccc;
  font-size: 40px;
}

/* Toolbar */
.toolbar-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 12px;
  border-bottom: 1px solid #e3e5e7;
  margin-bottom: 20px;
  user-select: none;
}

.toolbar-left {
  display: flex;
  gap: 32px;
}

.tool-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #61666d;
  font-size: 16px;
  transition: all 0.3s;
}

.tool-item:hover {
  color: #409eff; /* Blue hover */
}

.tool-item.active {
  color: #409eff; /* Blue active */
}

.tool-icon {
  font-size: 24px;
}

.tool-text {
  font-size: 14px;
}

/* Description */
.video-desc-container {
  margin: 20px 0;
  font-size: 14px;
  line-height: 24px;
  color: #18191c;
  white-space: pre-wrap;
}

.category-tag {
  margin-right: 10px;
  vertical-align: middle;
}

/* Comments */
.comment-container {
  margin-top: 24px;
}

/* Right Sidebar */
.uploader-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e3e5e7;
}

.up-info {
  display: flex;
  gap: 12px;
  align-items: center;
}

.up-text {
  display: flex;
  flex-direction: column;
}

.up-name {
  font-size: 16px;
  font-weight: 500;
  color: #18191c;
}

.up-desc {
  font-size: 12px;
  color: #9499a0;
  margin-top: 4px;
}

/* Recommendations */
.rec-list-container h3 {
  font-size: 16px;
  margin-bottom: 16px;
}

.rec-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.rec-card {
  display: flex;
  gap: 10px;
  cursor: pointer;
}

.rec-cover {
  width: 140px;
  height: 80px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
}

.rec-img {
  width: 100%;
  height: 100%;
  transition: transform 0.3s;
}

.rec-card:hover .rec-img {
  transform: scale(1.1);
}

.rec-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.rec-title {
  font-size: 14px;
  color: #18191c;
  line-height: 1.4;
  height: 40px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
}

.rec-card:hover .rec-title {
  color: #409eff;
}

.rec-up, .rec-stat {
  font-size: 12px;
  color: #9499a0;
}

@media (max-width: 1000px) {
  .page-container {
    flex-direction: column;
  }
  .right-column {
    width: 100%;
  }
  .rec-card {
    flex-direction: row;
  }
}
</style>
