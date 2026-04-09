<template>
  <div class="my-borrows-container">
    <div class="page-content">
      <!-- Header Section with Stats -->
      <div class="header-section">
        <div class="header-title">
          <h2>我的借阅</h2>
          <p>管理您的所有借阅申请和记录</p>
        </div>
        <div class="stats-overview">
          <div class="stat-item pending">
            <div class="stat-value">{{ counts.pending }}</div>
            <div class="stat-label">待审核</div>
          </div>
          <div class="stat-item borrowing">
            <div class="stat-value">{{ counts.borrowed }}</div>
            <div class="stat-label">进行中</div>
          </div>
          <div class="stat-item returned">
            <div class="stat-value">{{ counts.returned }}</div>
            <div class="stat-label">已归还</div>
          </div>
        </div>
      </div>

      <!-- Status Tabs -->
      <div class="tabs-container">
        <el-tabs v-model="activeTab" @tab-change="handleTabChange" class="custom-tabs">
          <el-tab-pane name="pending">
            <template #label>
              <span>待审核</span>
              <el-badge :value="counts.pending" :hidden="counts.pending === 0" type="warning" class="tab-badge" />
            </template>
          </el-tab-pane>
          <el-tab-pane name="approved">
            <template #label>
              <span>待领用</span>
              <el-badge :value="counts.approved || 0" :hidden="(counts.approved || 0) === 0" type="success" class="tab-badge" />
            </template>
          </el-tab-pane>
          <el-tab-pane name="borrowed">
            <template #label>
              <span>借用中</span>
              <el-badge :value="counts.borrowed" :hidden="counts.borrowed === 0" type="primary" class="tab-badge" />
            </template>
          </el-tab-pane>
          <el-tab-pane name="returned" label="已归还" />
        </el-tabs>
      </div>

      <!-- List Section -->
      <div class="list-container" v-loading="loading" element-loading-text="系统正在智能同步借阅记录...">
        <template v-if="borrowList.length > 0">
          <transition-group name="list" tag="div" class="card-grid">
            <div 
              v-for="item in borrowList" 
              :key="item.id" 
              class="borrow-card" 
              :class="item.status"
              @click="openDrawer(item)"
            >
              <div class="card-status-strip"></div>
              <div class="card-image">
                <el-image :src="item.resource_image" fit="cover" loading="lazy">
                  <template #error>
                    <div class="image-slot">
                      <el-icon><Picture /></el-icon>
                    </div>
                  </template>
                </el-image>
                <div class="status-badge">
                  {{ item.status_text }}
                </div>
                <div v-if="item.apply_reason" class="reason-badge">
                  {{ item.apply_reason }}
                </div>
              </div>
              
              <div class="card-content">
                <div class="card-header">
                  <h3 class="title" :title="item.resource_name">{{ item.resource_name }}</h3>
                  <span class="category" v-if="item.resource_category">{{ item.resource_category }}</span>
                  <span class="category" v-else-if="item.category_name">{{ item.category_name }}</span>
                </div>
                
                <div class="info-group">
                  <div class="info-row">
                    <el-icon><Calendar /></el-icon>
                    <span>计划使用：{{ formatTime(item.start_use_time) }}</span>
                  </div>
                  
                  <div class="info-row" v-if="item.expected_return_time">
                    <el-icon><Timer /></el-icon>
                    <span>
                      预计归还：{{ formatTime(item.expected_return_time) }}
                      <span v-if="item.status === 'borrowed'" :class="{ 'overdue-text': isOverdue(item.expected_return_time) }" style="margin-left: 4px;">
                        ({{ getRemainingTime(item.expected_return_time) }})
                      </span>
                    </span>
                  </div>
                  <div class="info-row" v-if="item.status === 'pending' && item.ai_suggestion">
                    <el-icon><Timer /></el-icon>
                    <span>AI 建议：{{ item.ai_suggestion }}</span>
                  </div>
                </div>

                <div class="action-row" v-if="item.status === 'approved' || item.status === 'borrowed'">
                  <el-button
                    v-if="item.status === 'approved'"
                    type="success"
                    size="small"
                    @click.stop="onConfirmReceive(item.id)"
                    :loading="actionLoading === item.id"
                  >
                    确认领用
                  </el-button>
                  <el-button
                    v-if="item.status === 'borrowed'"
                    type="primary"
                    size="small"
                    @click.stop="onConfirmReturn(item.id)"
                    :loading="actionLoading === item.id"
                  >
                    确认归还
                  </el-button>
                </div>

                <div class="card-actions" @click.stop>
                  <el-button 
                    v-if="item.status === 'pending'"
                    type="danger" 
                    plain 
                    size="small" 
                    @click="handleCancel(item.id)"
                    :loading="actionLoading === item.id"
                  >
                    撤回申请
                  </el-button>
                  <el-button 
                    v-if="item.status === 'rejected'"
                    type="info" 
                    plain 
                    size="small" 
                    @click="handleCancel(item.id)"
                    :loading="actionLoading === item.id"
                  >
                    删除记录
                  </el-button>
                </div>
              </div>
            </div>
          </transition-group>
          
          <!-- Pagination -->
          <div class="pagination-wrapper" v-if="total > pageSize">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :total="total"
              layout="prev, pager, next"
              @current-change="handlePageChange"
              background
            />
          </div>
        </template>
        
        <!-- Empty State -->
        <div v-else class="custom-empty">
          <el-empty :description="emptyText" :image-size="200">
             <template #image>
               <!-- Use a cute illustration or placeholder -->
               <img src="https://cdn.dribbble.com/users/285475/screenshots/2083086/dribbble_1.gif" alt="Empty" />
             </template>
          </el-empty>
        </div>
      </div>
    </div>

    <!-- Detail Drawer -->
    <el-drawer
      v-model="drawerVisible"
      title="借阅详情"
      direction="rtl"
      size="400px"
    >
      <div v-if="currentItem" class="drawer-content">
        <!-- Resource Info -->
        <div class="drawer-header">
          <el-image :src="currentItem.resource_image" class="drawer-img" fit="cover" />
          <div class="drawer-title">
             <h3>{{ currentItem.resource_name }}</h3>
             <el-tag :type="getStatusType(currentItem.status)">{{ currentItem.status_text }}</el-tag>
          </div>
        </div>

        <!-- AI Audit Brief -->
        <div v-if="currentItem.status === 'rejected' && currentItem.reject_reason" class="ai-brief">
           <el-alert
            title="审核反馈"
            type="error"
            :description="currentItem.reject_reason"
            show-icon
            :closable="false"
          />
        </div>

        <div v-if="currentItem.status === 'pending'" class="ai-brief">
           <el-alert
            :title="currentItem.reject_reason ? 'AI 预审反馈' : 'AI 预审中'"
            :type="currentItem.reject_reason && currentItem.reject_reason.includes('通过') ? 'success' : 'info'"
            :description="currentItem.reject_reason || '系统正在评估您的借阅请求，请耐心等待。'"
            show-icon
            :closable="false"
          />
        </div>

        <!-- Timeline -->
        <div class="timeline-section">
          <h4>申请进度</h4>
          <el-timeline>
            <el-timeline-item
              :timestamp="formatTime(currentItem.start_use_time)"
              placement="top"
              type="primary"
              :hollow="true"
            >
              提交申请
              <p class="timeline-desc">申请理由：{{ currentItem.apply_reason }}</p>
            </el-timeline-item>
            
            <el-timeline-item
              v-if="currentItem.status !== 'pending'"
              :timestamp="formatTime(currentItem.start_use_time)" 
              :type="getStatusType(currentItem.status)"
            >
              {{ currentItem.status_text }}
            </el-timeline-item>

            <el-timeline-item
              v-if="currentItem.status === 'borrowed'"
              :timestamp="formatTime(currentItem.expected_return_time)"
              placement="top"
            >
              预计归还
            </el-timeline-item>
             <el-timeline-item
              v-if="currentItem.status === 'returned'"
              :timestamp="formatTime(currentItem.actual_return_time || '')"
              type="success"
            >
              实际归还
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Picture, Calendar, Timer } from '@element-plus/icons-vue'
import { getBorrowCounts, getMyBorrows, cancelBorrow, confirmReceive, confirmReturn, type BorrowRecord } from '@/api/borrow'

const router = useRouter()
const route = useRoute()

// State Management
const activeTab = ref((route.query.status as string) || 'pending')
const counts = ref({ pending: 0, approved: 0, borrowed: 0, returned: 0, rejected: 0 })
const borrowList = ref<BorrowRecord[]>([])
const loading = ref(false)
const actionLoading = ref<number | null>(null)
const drawerVisible = ref(false)
const currentItem = ref<BorrowRecord | null>(null)

// Pagination
const currentPage = ref(1)
const pageSize = ref(8)
const total = ref(0)

// Status Helper
const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    pending: 'warning',
    borrowed: 'primary',
    returned: 'success',
    rejected: 'danger'
  }
  return map[status] || 'info'
}

// Drawer Control
const openDrawer = (item: BorrowRecord) => {
  currentItem.value = item
  drawerVisible.value = true
}

// Empty State Text
const emptyText = computed(() => {
  const map: Record<string, string> = {
    pending: '没有待审核的申请',
    approved: '没有待领用的记录',
    borrowed: '没有正在借阅的物品',
    returned: '没有已归还的记录',
    rejected: '没有被拒绝的记录'
  }
  return map[activeTab.value] || '暂无数据'
})

// Time Formatting
const formatTime = (timeStr: string) => {
  if (!timeStr) return '-'
  return new Date(timeStr).toLocaleString()
}

const getRemainingTime = (endTime: string) => {
  if (!endTime) return ''
  const end = new Date(endTime).getTime()
  const now = Date.now()
  const diff = end - now
  
  if (diff <= 0) return '已超期'
  
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  
  if (days > 0) return `剩余 ${days}天${hours}小时`
  return `剩余 ${hours}小时`
}

const isOverdue = (endTime: string) => {
  if (!endTime) return false
  return new Date(endTime).getTime() < Date.now()
}

// Fetch Counts
const fetchCounts = async () => {
  try {
    const res = await getBorrowCounts()
    counts.value = res
  } catch (error) {
    console.error('Failed to fetch counts:', error)
  }
}

// Fetch List
const fetchList = async () => {
  loading.value = true
  try {
    const status = activeTab.value === 'all' ? undefined : activeTab.value
    const res = await getMyBorrows({
      status,
      page: currentPage.value,
      pageSize: pageSize.value
    })
    borrowList.value = res.results
    total.value = res.count
  } catch (err) {
    console.error(err)
    ElMessage.error('获取列表失败')
  } finally {
    loading.value = false
  }
}

// Tab Change
const handleTabChange = () => {
  const status = activeTab.value
  router.replace({ query: { ...route.query, status } })
  currentPage.value = 1
  fetchList()
}

// Page Change
const handlePageChange = () => {
  fetchList()
}

// Cancel / Delete Application
const handleCancel = async (id: number) => {
  actionLoading.value = id
  try {
    await cancelBorrow(id)
    ElMessage.success('操作成功')
    // Refresh data
    fetchCounts()
    fetchList()
  } catch (error) {
    console.error(error)
    // Error handled by request interceptor usually, but safe to log
  } finally {
    actionLoading.value = null
  }
}

// Initialization
onMounted(() => {
  fetchCounts()
  fetchList()
})

// Actions
const onConfirmReceive = async (id: number) => {
  actionLoading.value = id
  try {
    await confirmReceive(id)
    ElMessage.success('已确认领用')
    fetchCounts()
    fetchList()
  } catch (e) {
    void e
  } finally {
    actionLoading.value = null
  }
}

const onConfirmReturn = async (id: number) => {
  actionLoading.value = id
  try {
    await confirmReturn(id)
    ElMessage.success('已确认归还')
    fetchCounts()
    fetchList()
  } catch (e) {
    void e
  } finally {
    actionLoading.value = null
  }
}
</script>

<style scoped>
.my-borrows-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  background-image: radial-gradient(#e0e5eb 2px, transparent 2px);
  background-size: 24px 24px;
  padding: 24px;
}

.page-content {
  max-width: 1200px;
  margin: 0 auto;
  position: relative;
}

/* Decorative background shapes */
.page-content::before {
  content: '';
  position: absolute;
  top: -10px;
  right: -20px;
  width: 200px;
  height: 200px;
  background: radial-gradient(circle, rgba(64, 158, 255, 0.08) 0%, transparent 70%);
  border-radius: 50%;
  z-index: -1;
  pointer-events: none;
}

.page-content::after {
  content: '';
  position: absolute;
  bottom: 20px;
  left: -40px;
  width: 150px;
  height: 150px;
  background: radial-gradient(circle, rgba(230, 162, 60, 0.08) 0%, transparent 70%);
  border-radius: 50%;
  z-index: -1;
  pointer-events: none;
}

/* Header & Stats */
.header-section {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 24px;
}

.header-title h2 {
  font-size: 24px;
  color: #303133;
  margin: 0 0 8px 0;
  font-weight: 600;
}

.header-title p {
  color: #909399;
  font-size: 14px;
  margin: 0;
}

.stats-overview {
  display: flex;
  gap: 16px;
}

.stat-item {
  background: white;
  padding: 12px 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  text-align: center;
  min-width: 100px;
  border-left: 4px solid transparent;
}

.stat-item.pending { border-left-color: #E6A23C; }
.stat-item.borrowing { border-left-color: #409EFF; }
.stat-item.returned { border-left-color: #67C23A; }

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #303133;
  line-height: 1.2;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

/* Tabs */
.tabs-container {
  background: white;
  padding: 0 20px;
  border-radius: 8px 8px 0 0;
  border-bottom: 1px solid #ebeef5;
}

.custom-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 0;
}

.custom-tabs :deep(.el-tabs__item) {
  height: 50px;
  line-height: 50px;
  font-size: 14px;
}

.tab-badge :deep(.el-badge__content) {
  margin-top: 10px;
  margin-right: -5px;
}

.robot-icon {
  margin-left: 4px;
  font-size: 16px;
}

/* List Container */
.list-container {
  background: white;
  min-height: 500px;
  padding: 24px;
  border-radius: 0 0 8px 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

/* Borrow Card */
.borrow-card {
  position: relative;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  cursor: pointer;
  display: flex;
  flex-direction: column;
}

.borrow-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

/* Status Color Strip */
.card-status-strip {
  position: absolute;
  top: 0;
  left: 0;
  bottom: 0;
  width: 4px;
  z-index: 2;
}

.borrow-card.pending .card-status-strip { background: #E6A23C; }
.borrow-card.borrowed .card-status-strip { background: #409EFF; }
.borrow-card.rejected .card-status-strip { background: #F56C6C; }
.borrow-card.returned .card-status-strip { background: #67C23A; }

.card-image {
  position: relative;
  height: 160px;
  overflow: hidden;
  background-color: #f5f7fa;
}

.card-image .el-image {
  width: 100%;
  height: 100%;
}

.status-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 10px;
  background: rgba(0, 0, 0, 0.65);
  color: white;
  font-size: 12px;
  border-radius: 4px;
  backdrop-filter: blur(4px);
}

.reason-badge {
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 8px;
  padding: 6px 10px;
  background: rgba(0, 0, 0, 0.55);
  color: white;
  font-size: 12px;
  border-radius: 6px;
  line-height: 1.35;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  backdrop-filter: blur(4px);
}

.card-content {
  padding: 16px 16px 16px 20px; /* Left padding for strip space */
  flex: 1;
  display: flex;
  flex-direction: column;
}

.card-header {
  margin-bottom: 12px;
}

.title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 6px 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.category {
  font-size: 12px;
  color: #909399;
  background-color: #f4f4f5;
  padding: 2px 8px;
  border-radius: 4px;
}

.info-group {
  margin-bottom: 16px;
}

.info-row {
  display: flex;
  align-items: center;
  font-size: 13px;
  color: #606266;
  margin-bottom: 6px;
}

.info-row .el-icon {
  margin-right: 8px;
  font-size: 14px;
  color: #909399;
}

.card-actions {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
  border-top: 1px solid #f0f2f5;
  padding-top: 12px;
}

.custom-empty {
  padding: 40px 0;
  text-align: center;
}

.custom-empty img {
  width: 200px;
  height: auto;
  opacity: 0.8;
}

/* Drawer Styles */
.drawer-content {
  padding: 0 20px;
}

.drawer-header {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.drawer-img {
  width: 80px;
  height: 80px;
  border-radius: 6px;
  flex-shrink: 0;
}

.drawer-title h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
  color: #303133;
}

.ai-brief {
  margin-bottom: 24px;
}

.timeline-section h4 {
  margin: 0 0 16px 0;
  font-size: 15px;
  color: #303133;
}


.overdue-text {
  color: #F56C6C;
  font-weight: bold;
}
.timeline-desc {
  font-size: 12px;
  color: #909399;
  margin: 4px 0 0 0;
}
</style>
