<template>
  <el-header 
    class="header-nav" 
    height="64px"
  >
    <div class="header-content">
      <!-- Logo/System name -->
      <div class="logo-section">
        <span class="logo-text">校园资源共享系统</span>
      </div>

      <!-- Nav menu -->
      <el-menu
        :default-active="activeMenu"
        mode="horizontal"
        class="nav-menu"
        @select="handleMenuSelect"
      >
        <el-menu-item index="home">
          <el-icon><House /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-menu-item index="resource-center">
          <el-icon><FolderOpened /></el-icon>
          <span>资源中心</span>
        </el-menu-item>
        <el-menu-item index="my-borrow">
          <el-icon><List /></el-icon>
          <span>我的借用</span>
        </el-menu-item>
        <el-menu-item index="notification">
          <div class="notification-item">
            <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="notif-badge">
              <el-icon><Bell /></el-icon>
            </el-badge>
            <span style="margin-left: 5px">消息通知</span>
          </div>
        </el-menu-item>
      </el-menu>

      <!-- Actions -->
      <div class="header-actions">
        <template v-if="currentUser">
          <el-button type="primary" :icon="Upload" @click="handleUploadClick">
            <span>上传资源</span>
          </el-button>
          <el-dropdown @command="handleUserCommand">
            <span class="user-info">
              <el-avatar :size="32" :src="userAvatar">
                <template #default><el-icon><UserFilled /></el-icon></template>
              </el-avatar>
              <span class="username">{{ currentUser }}</span>
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="settings">设置</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button @click="handleLogin">登录</el-button>
          <el-button type="primary" @click="handleRegister">注册</el-button>
        </template>
      </div>
    </div>
  </el-header>
</template>

<script setup lang="ts">
import { ref, watchEffect, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getUnreadCount } from '@/api/notification'
import {
  House,
  FolderOpened,
  List,
  Bell,
  Upload,
  UserFilled,
  ArrowDown,
} from '@element-plus/icons-vue'

defineProps<{
  handleSelect?: (key: string, keyPath: string[]) => void
}>()

const router = useRouter()
const route = useRoute()

const activeMenu = ref('home')
const currentUser = ref('')
const userAvatar = ref('')
const unreadCount = ref(0)
let pollTimer: number | null = null

const fetchUnread = async () => {
  if (!localStorage.getItem('token')) return
  try {
    const res = await getUnreadCount()
    if (res.status) {
      unreadCount.value = res.unread_count
    }
  } catch (e) {
    console.error(e)
  }
}

const checkLoginStatus = () => {
  const token = localStorage.getItem('token')
  const userInfoStr = localStorage.getItem('userInfo')
  if (token && userInfoStr) {
    try {
      const userInfo = JSON.parse(userInfoStr)
      currentUser.value = userInfo.username || 'User'
      userAvatar.value = userInfo.avatar_url || userInfo.avatar || 'https://xiaolu96749-1316641885.cos.ap-beijing.myqcloud.com/default_img/img.png'
    } catch (e) {
      console.error('Failed to parse user info', e)
    }
  }
}

onMounted(() => {
  checkLoginStatus()
  fetchUnread()
  pollTimer = window.setInterval(fetchUnread, 120000) // 120s poll
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})

const handleMenuSelect = (key: string) => {
  activeMenu.value = key
  if (key === 'home') {
    router.push({ name: 'home' })
    return
  }
  if (key === 'resource-center') {
    router.push({ name: 'resource-center' })
    return
  }
  if (key === 'my-borrow') {
    router.push({ name: 'my-borrows' })
    return
  }
  if (key === 'notification') {
    router.push({ name: 'notification' })
    return
  }
}

const handleLogin = () => {
  router.push('/login')
}

const handleRegister = () => {
  router.push('/register')
}

const handleUploadClick = () => {
  router.push({ name: 'upload-resource' })
}

const handleUserCommand = (command: string) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
    currentUser.value = ''
    ElMessage.success('已退出登录')
    router.push('/')
  }
}

watchEffect(() => {
  if (route.name === 'home') activeMenu.value = 'home'
  else if (route.name === 'resource-center' || route.name === 'resource-detail') {
    activeMenu.value = 'resource-center'
  } else if (route.name === 'my-borrows') {
    activeMenu.value = 'my-borrow'
  } else if (route.name === 'notification') {
    activeMenu.value = 'notification'
  } else if (route.name === 'user-profile') {
    activeMenu.value = 'profile'
  }
})
</script>

<style scoped>
.header-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background-color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  padding: 0;
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}

.logo-section {
  display: flex;
  align-items: center;
  margin-right: 40px;
  flex-shrink: 0;
}

.logo-text {
  font-size: 20px;
  font-weight: 600;
  color: #409eff; /* Changed to primary color */
  letter-spacing: 1px;
}

.nav-menu {
  flex: 1;
  border-bottom: none !important;
  height: 64px;
  background: transparent;
}

.nav-menu :deep(.el-menu-item) {
  height: 64px;
  line-height: 64px;
  font-size: 16px;
  color: #606266;
}

.nav-menu :deep(.el-menu-item.is-active) {
  color: #409eff;
  font-weight: 500;
  border-bottom: 2px solid #409eff;
}

.nav-menu :deep(.el-menu-item:hover) {
  background-color: rgba(64, 158, 255, 0.05);
  color: #409eff;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-left: 20px;
  flex-shrink: 0;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.username {
  margin: 0 8px;
  font-size: 14px;
  color: #606266;
}
/* Add styling for badge alignment */
.notification-item {
  display: flex;
  align-items: center;
  height: 100%;
}
.notif-badge :deep(.el-badge__content) {
  top: 10px;
  right: 0;
}
</style>
