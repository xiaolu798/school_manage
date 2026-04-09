<template>
  <div class="notification-list-view">
    <HeaderNav />
    
    <div class="page-container">
      <div class="header-bar">
        <h2>消息通知</h2>
        <el-button type="primary" plain size="small" @click="handleMarkAllRead">全部已读</el-button>
      </div>

      <div class="notif-content" v-loading="loading">
        <el-empty v-if="notifications.length === 0 && !loading" description="暂无消息" />
        
        <div 
          v-else
          class="notif-card" 
          v-for="item in notifications" 
          :key="item.id"
          :class="{ 'is-read': item.is_read }"
          @click="handleItemClick(item)"
        >
          <div class="icon-box" :class="getCategoryClass(item.category)">
            <el-icon><component :is="getCategoryIcon(item.category)" /></el-icon>
          </div>
          
          <div class="main-info">
            <div class="top-row">
              <span class="title">{{ item.title }}</span>
              <span class="time">{{ item.created_time }}</span>
            </div>
            <div class="content-row">
              {{ item.content }}
            </div>
            <div class="sender-row" v-if="item.sender_name">
              <span class="sender">来自: {{ item.sender_name }}</span>
            </div>
          </div>

          <div class="status-dot" v-if="!item.is_read"></div>
        </div>
      </div>
    </div>
    
    <PageFooter />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import HeaderNav from '@/components/home/HeaderNav.vue'
import PageFooter from '@/components/home/PageFooter.vue'
import { 
  getNotifications, 
  markAsRead, 
  markAllAsRead, 
  type Notification 
} from '@/api/notification'
import {
  ChatDotRound,
  Connection,
  CircleCheckFilled,
  WarningFilled,
  SuccessFilled,
  BellFilled
} from '@element-plus/icons-vue'

const router = useRouter()
const loading = ref(false)
const notifications = ref<Notification[]>([])

// Icons mapping
const getCategoryIcon = (cat: string) => {
  switch(cat) {
    case 'comment': return ChatDotRound
    case 'reply': return Connection
    case 'borrow': return CircleCheckFilled
    case 'remind': return WarningFilled
    case 'return': return SuccessFilled
    case 'system': return BellFilled
    default: return BellFilled
  }
}

const getCategoryClass = (cat: string) => {
  return `icon-${cat}`
}

const fetchList = async () => {
  loading.value = true
  try {
    const res = await getNotifications()
    // Backend returns list directly? The user said "GET /api/notifications/list/"
    // But usually DRF ListAPIView returns array or {count, results}.
    // User interface says: "status": true ? No, user provided DRF code: `class NotificationListView(ListAPIView): serializer_class = ...`
    // ListAPIView default pagination returns `{ count, next, previous, results: [] }` OR just `[]` if pagination off.
    // Let's assume pagination might be default on or off.
    // Wait, the previous endpoints returned {status: true, data: ...}. 
    // BUT `ListAPIView` is a generic view. Unless overridden `list` method, it returns standard DRF response.
    // Standard DRF with PageNumberPagination: `{ count: 10, next: ..., previous: ..., results: [...] }`
    // User code provided:
    // class NotificationListView(ListAPIView): ...
    // It does NOT override `list` method to add "status": true wrapper.
    // So response is likely standard DRF.
    // However, my `request.ts` interceptor expects `res.status === false` for errors? 
    // It only checks `if (res && typeof res === 'object' && res.status === false)`.
    // If DRF returns array `[]`, `res.status` is undefined, so it passes.
    // If DRF returns pagination object, `res.status` is undefined, so it passes.
    
    // Let's handle both array and pagination object.
    const raw = res as unknown as { results?: Notification[], data?: Notification[] }
    if (Array.isArray(raw)) {
      notifications.value = raw
    } else if (raw.results && Array.isArray(raw.results)) {
      notifications.value = raw.results
    } else if (raw.data && Array.isArray(raw.data)) {
      // Just in case user wrapped it globally
      notifications.value = raw.data
    } else {
      notifications.value = []
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleMarkAllRead = async () => {
  try {
    const res = await markAllAsRead()
    if (res.status) {
      ElMessage.success('全部已读')
      notifications.value.forEach(n => n.is_read = true)
    }
  } catch (e) {
    console.error(e)
  }
}

const handleItemClick = async (item: Notification) => {
  // Mark read if needed
  if (!item.is_read) {
    item.is_read = true // optimistic update
    try {
      await markAsRead(item.id)
    } catch(e) {
      console.error(e)
    }
  }

  // Navigate
  if (item.related_id) {
    // Assume all point to resource detail for now, unless category dictates otherwise
    router.push(`/resources/${item.related_id}`)
  }
}

onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.notification-list-view {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-top: 64px;
}

.page-container {
  max-width: 1000px;
  margin: 24px auto;
  background: #fff;
  border-radius: 8px;
  min-height: 600px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.header-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.header-bar h2 {
  font-size: 20px;
  margin: 0;
  color: #333;
}

.notif-card {
  display: flex;
  align-items: flex-start;
  padding: 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
  border-bottom: 1px solid #f0f0f0;
}

.notif-card:hover {
  background-color: #fafafa;
}

.notif-card.is-read {
  opacity: 0.7;
}

.notif-card.is-read .status-dot {
  display: none;
}

/* Icon Styles */
.icon-box {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  flex-shrink: 0;
  color: #fff;
  font-size: 20px;
}

.icon-comment { background-color: #409eff; } /* Blue */
.icon-reply { background-color: #67c23a; } /* Green */
.icon-borrow { background-color: #e6a23c; } /* Orange */
.icon-remind { background-color: #f56c6c; } /* Red */
.icon-return { background-color: #67c23a; } /* Green */
.icon-system { background-color: #909399; } /* Grey */
.icon-audit { background-color: #909399; }

.main-info {
  flex: 1;
}

.top-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.title {
  font-weight: 500;
  color: #333;
  font-size: 16px;
}

.time {
  font-size: 12px;
  color: #999;
}

.content-row {
  color: #666;
  font-size: 14px;
  line-height: 1.5;
  margin-bottom: 8px;
}

.sender-row {
  font-size: 12px;
  color: #999;
}

.status-dot {
  width: 8px;
  height: 8px;
  background-color: #f56c6c;
  border-radius: 50%;
  position: absolute;
  top: 20px;
  right: 10px;
}
</style>
