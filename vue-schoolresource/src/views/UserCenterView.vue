<template>
  <div class="user-center-container">
    <HeaderNav />
    
    <div class="page-content">
      <div class="layout-container">
        <!-- Left Sidebar -->
        <div class="sidebar-card">
          <div class="user-brief">
            <el-avatar :size="80" :src="userProfile.avatar_url" class="avatar-hover">
              <img src="https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png"/>
            </el-avatar>
            <h3 class="username">{{ userProfile.username }}</h3>
            <p class="email">{{ userProfile.email }}</p>
          </div>
          
          <div class="menu-list">
            <div 
              class="menu-item" 
              :class="{ active: activeTab === 'profile' }"
              @click="handleTabChange('profile')"
            >
              <el-icon><User /></el-icon>
              <span>个人资料</span>
            </div>
            <div class="menu-item" :class="{ active: activeTab === 'my-resources' }" @click="handleTabChange('my-resources')">
              <el-icon><Files /></el-icon>
              <span>我的资源</span>
            </div>
            <div class="menu-item" :class="{ active: activeTab === 'favorites' }" @click="handleTabChange('favorites')">
              <el-icon><Star /></el-icon>
              <span>我的收藏</span>
            </div>
            <div class="menu-item" :class="{ active: activeTab === 'likes' }" @click="handleTabChange('likes')">
              <el-icon><IconLike /></el-icon>
              <span>我的点赞</span>
            </div>
          </div>
        </div>

        <!-- Right Content Area -->
        <div class="main-content">
          <div v-if="activeTab === 'profile'" class="content-card">
            <h2 class="card-title">个人资料</h2>
            
            <el-tabs v-model="profileTab" class="profile-tabs">
              <el-tab-pane label="基本信息" name="basic">
                <div class="profile-form-container">
                  <el-form 
                    :model="userProfile" 
                    label-width="100px" 
                    label-position="right"
                    class="profile-form"
                  >
                    <el-form-item label="用户名">
                      <el-input v-model="userProfile.username" disabled />
                    </el-form-item>

                    <el-form-item label="头像">
                      <div class="avatar-uploader-wrapper">
                        <el-avatar :size="64" :src="userProfile.avatar_url" />
                        <el-upload
                          class="avatar-uploader"
                          action=""
                          :show-file-list="false"
                          :http-request="handleAvatarUpload"
                          :before-upload="beforeAvatarUpload"
                        >
                          <el-button type="primary" size="small" :loading="uploading">更换头像</el-button>
                        </el-upload>
                      </div>
                    </el-form-item>

                    <el-form-item label="角色">
                      <el-input :model-value="roleMap[userProfile.role] || userProfile.role" disabled />
                    </el-form-item>

                    <el-form-item label="邮箱">
                      <el-input v-model="userProfile.email" placeholder="请输入邮箱" />
                    </el-form-item>

                    <el-form-item label="手机号">
                      <el-input v-model="userProfile.contact" placeholder="请输入手机号" />
                    </el-form-item>

                    <el-form-item label="学院">
                      <el-input v-model="userProfile.college" placeholder="请输入学院" />
                    </el-form-item>

                    <el-form-item label="专业" v-if="userProfile.role === 'student'">
                      <el-input v-model="userProfile.major" placeholder="请输入专业" />
                    </el-form-item>

                    <el-form-item>
                      <el-button type="primary" @click="saveProfile" :loading="saving">保存修改</el-button>
                    </el-form-item>
                  </el-form>
                </div>
              </el-tab-pane>
              <el-tab-pane label="修改密码" name="password">
                <el-empty description="暂未开放修改密码功能" />
              </el-tab-pane>
              <el-tab-pane label="账号绑定" name="binding">
                <el-empty description="暂无绑定信息" />
              </el-tab-pane>
            </el-tabs>
          </div>

          <div v-else-if="activeTab === 'my-resources'" class="content-card">
            <h2 class="card-title">我的资源</h2>
            <div v-if="loadingMyResources" class="loading-state">
              <el-skeleton :rows="3" animated />
            </div>
            <div v-else-if="myResources.length > 0" class="resource-list">
              <el-table :data="myResources" style="width: 100%" border>
                <el-table-column prop="name" label="资源名称" min-width="150" show-overflow-tooltip />
                <el-table-column label="预览图" width="100">
                  <template #default="{ row }">
                    <el-image 
                      style="width: 60px; height: 60px; border-radius: 4px"
                      :src="row.image" 
                      fit="cover"
                      :preview-src-list="[row.image]"
                      preview-teleported
                    />
                  </template>
                </el-table-column>
                <el-table-column prop="category_name" label="分类" width="120" />
                <el-table-column prop="unit_name" label="单位" width="120" />
                <el-table-column label="状态" width="100">
                  <template #default="{ row }">
                    <el-tag :type="row.can_borrow ? 'success' : 'info'">
                      {{ row.can_borrow ? '可借' : '不可借' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="views" label="浏览量" width="80" align="center" />
                <el-table-column prop="created_time" label="上传时间" width="160">
                  <template #default="{ row }">
                    {{ formatCreatedTime(row.created_time) }}
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="120" fixed="right">
                  <template #default="{ row }">
                    <el-popconfirm
                      title="确定要删除该资源吗？"
                      @confirm="handleDeleteResource(row)"
                    >
                      <template #reference>
                        <el-button type="danger" size="small" :loading="row.deleting">删除</el-button>
                      </template>
                    </el-popconfirm>
                  </template>
                </el-table-column>
              </el-table>
            </div>
            <el-empty v-else description="暂无上传资源" />
          </div>
          
          <div v-else-if="activeTab === 'favorites'" class="content-card">
            <h2 class="card-title">我的收藏</h2>
            <div v-if="loadingFavorites" class="loading-state">
              <el-skeleton :rows="3" animated />
            </div>
            <div v-else-if="myFavorites.length > 0" class="resource-grid">
              <div 
                v-for="item in myFavorites" 
                :key="item.id" 
                class="resource-item"
                @click="router.push(`/resources/${item.resource}`)"
              >
                <el-image 
                  :src="item.resource_image && item.resource_image.startsWith('http') 
                    ? item.resource_image 
                    : `http://127.0.0.1:8000${item.resource_image}`" 
                  class="resource-img" 
                  fit="cover" 
                />
                <div class="resource-info">
                  <h3 class="resource-name">{{ item.resource_name }}</h3>
                  <span class="resource-time">{{ new Date(item.created_at).toLocaleDateString() }} 收藏</span>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无收藏记录" />
          </div>

          <div v-else-if="activeTab === 'likes'" class="content-card">
            <h2 class="card-title">我的点赞</h2>
            <div v-if="loadingLikes" class="loading-state">
              <el-skeleton :rows="3" animated />
            </div>
            <div v-else-if="myLikes.length > 0" class="resource-grid">
              <div 
                v-for="item in myLikes" 
                :key="item.id" 
                class="resource-item"
                @click="router.push(`/resources/${item.resource_id}`)"
              >
                <el-image 
                  :src="item.resource_image && item.resource_image.startsWith('http') 
                    ? item.resource_image 
                    : `http://127.0.0.1:8000${item.resource_image}`" 
                  class="resource-img" 
                  fit="cover" 
                />
                <div class="resource-info">
                  <h3 class="resource-name">{{ item.resource_name }}</h3>
                  <span class="resource-time">{{ new Date(item.created_at).toLocaleDateString() }} 点赞</span>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无点赞记录" />
          </div>

          <div v-else class="content-card">
             <el-empty description="功能开发中..." />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { defineComponent, h, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, type UploadRequestOptions } from 'element-plus'
import HeaderNav from '@/components/home/HeaderNav.vue'
import { getUserProfile, updateUserProfile, uploadAvatar, type UserProfile, type UpdateProfileData } from '@/api/user'
import { getMyFavorites, getMyLikes, type FavoriteItem, type LikeItem } from '@/api/interaction'
import { getMyUploads, deleteMyResource, type UploadedResource } from '@/api/resource'
import { User, Star, Files } from '@element-plus/icons-vue'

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

const router = useRouter()
const route = useRoute()
const activeTab = ref('profile')
const profileTab = ref('basic')
const uploading = ref(false)
const saving = ref(false)

const roleMap: Record<string, string> = {
  student: '学生',
  teacher: '教师',
  admin: '管理员'
}

const userProfile = ref<UserProfile>({
  username: '',
  email: '',
  role: 'student',
  avatar_url: '',
  college: '',
  major: '',
  contact: ''
})

const myFavorites = ref<FavoriteItem[]>([])
const myLikes = ref<LikeItem[]>([])
const loadingFavorites = ref(false)
const loadingLikes = ref(false)

const myResources = ref<(UploadedResource & { deleting?: boolean })[]>([])
const loadingMyResources = ref(false)

const formatCreatedTime = (t: string) => {
  if (!t) return ''
  return t.includes('T') ? t.split('T')[0] : t
}

const fetchProfile = async () => {
  try {
    const res = await getUserProfile()
    if (res.status && res.data) {
      userProfile.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch profile', error)
    ElMessage.error('获取个人资料失败')
  }
}

const fetchFavorites = async () => {
  loadingFavorites.value = true
  try {
    const res = await getMyFavorites()
    if (res.status && res.data) {
      myFavorites.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch favorites', error)
  } finally {
    loadingFavorites.value = false
  }
}

const fetchLikes = async () => {
  loadingLikes.value = true
  try {
    const res = await getMyLikes()
    if (res.status && res.data) {
      myLikes.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch likes', error)
  } finally {
    loadingLikes.value = false
  }
}

const fetchMyResources = async () => {
  loadingMyResources.value = true
  try {
    const res = await getMyUploads()
    // Check if it's an array directly or inside data
    // The api function already handles this but let's be safe with assignment
    myResources.value = Array.isArray(res) ? res : []
  } catch (error) {
    console.error('Failed to fetch my resources', error)
  } finally {
    loadingMyResources.value = false
  }
}

const handleDeleteResource = async (row: UploadedResource & { deleting?: boolean }) => {
  row.deleting = true
  try {
    const res = await deleteMyResource(row.id)
    if (res.status === 'success') {
      ElMessage.success(res.message || '删除成功')
      // Remove from list
      myResources.value = myResources.value.filter(item => item.id !== row.id)
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (error) {
    console.error('Failed to delete resource', error)
    ElMessage.error('删除失败')
  } finally {
    row.deleting = false
  }
}

const handleTabChange = (tab: string) => {
  activeTab.value = tab
  if (tab === 'favorites') {
    fetchFavorites()
  } else if (tab === 'likes') {
    fetchLikes()
  } else if (tab === 'my-resources') {
    fetchMyResources()
  }
}

const handleAvatarUpload = async (options: UploadRequestOptions) => {
  const { file } = options
  const formData = new FormData()
  formData.append('avatar', file)
  
  uploading.value = true
  try {
    const res = await uploadAvatar(formData)
    if (res.status) {
      userProfile.value.avatar_url = res.url
      ElMessage.success('头像上传成功')
    } else {
      ElMessage.error(res.msg || '头像上传失败')
    }
  } catch (error) {
    console.error('Avatar upload error', error)
    ElMessage.error('头像上传出错')
  } finally {
    uploading.value = false
  }
}

const beforeAvatarUpload = (rawFile: File) => {
  if (rawFile.type !== 'image/jpeg' && rawFile.type !== 'image/png') {
    ElMessage.error('头像必须是 JPG 或 PNG 格式!')
    return false
  } else if (rawFile.size / 1024 / 1024 > 2) {
    ElMessage.error('头像大小不能超过 2MB!')
    return false
  }
  return true
}

const saveProfile = async () => {
  saving.value = true
  try {
    const updateData: UpdateProfileData = {
      email: userProfile.value.email,
      contact: userProfile.value.contact || '',
      college: userProfile.value.college || ''
    }
    
    if (userProfile.value.role === 'student') {
      updateData.major = userProfile.value.major || ''
    }

    const res = await updateUserProfile(updateData)
    
    if (res.status) {
      ElMessage.success('个人资料更新成功')
      // Update local profile with returned data to ensure sync
      if (res.data) {
        userProfile.value = res.data
      }
    } else {
      ElMessage.error(res.msg || '更新失败')
    }
  } catch (error) {
    console.error('Save profile error', error)
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  fetchProfile()
  const initialTab = typeof route.query.tab === 'string' ? route.query.tab : ''
  if (initialTab) {
    handleTabChange(initialTab)
  }
})
</script>

<style scoped>
.user-center-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  background-image: radial-gradient(#e0e5eb 2px, transparent 2px);
  background-size: 24px 24px;
  padding-top: 64px; /* Add padding to prevent header overlap */
}

.page-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.layout-container {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}

/* Sidebar Styles */
.sidebar-card {
  width: 280px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  overflow: hidden;
  flex-shrink: 0;
}

.user-brief {
  padding: 32px 20px;
  text-align: center;
  border-bottom: 1px solid #f0f2f5;
}

.username {
  margin-top: 16px;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.email {
  margin-top: 8px;
  font-size: 14px;
  color: #909399;
}

.menu-list {
  padding: 12px 0;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 12px 24px;
  cursor: pointer;
  color: #606266;
  transition: all 0.3s;
  font-size: 15px;
}

.menu-item .el-icon {
  margin-right: 12px;
  font-size: 18px;
}

.menu-item:hover {
  background-color: #f5f7fa;
  color: #409eff;
}

.menu-item.active {
  background-color: #ecf5ff;
  color: #409eff;
  border-right: 3px solid #409eff;
}

/* Main Content Styles */
.main-content {
  flex: 1;
  min-width: 0;
}

.content-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 24px 32px;
  min-height: 600px;
}

.card-title {
  font-size: 20px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 24px;
}

.profile-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 1px;
  background-color: #f0f2f5;
}

.profile-form-container {
  max-width: 600px;
  margin-top: 24px;
  padding-left: 20px;
}

.avatar-uploader-wrapper {
  display: flex;
  align-items: center;
  gap: 20px;
}

:deep(.el-form-item__label) {
  font-weight: normal;
  color: #606266;
}

:deep(.el-input.is-disabled .el-input__wrapper) {
  background-color: #f5f7fa;
  box-shadow: none;
  border: 1px solid #e4e7ed;
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
}

.resource-item {
  border: 1px solid #ebeef5;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
}

.resource-item:hover {
  transform: translateY(-5px);
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.resource-img {
  width: 100%;
  height: 150px;
  display: block;
}

.resource-info {
  padding: 10px;
}

.resource-name {
  font-size: 14px;
  color: #303133;
  margin: 0 0 5px 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.resource-time {
  font-size: 12px;
  color: #909399;
}

.loading-state {
  padding: 20px;
}

.upload-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.upload-meta {
  margin-top: 8px;
}

.upload-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 16px;
}

.upload-thumb-placeholder {
  width: 86px;
  height: 86px;
  border-radius: 6px;
  background: #f5f7fa;
  border: 1px dashed #dcdfe6;
}

.upload-errors {
  margin-top: 18px;
}

.error-list {
  padding-left: 18px;
  margin: 8px 0 0 0;
}

.upload-result {
  margin-top: 22px;
}

.result-title {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}
</style>
