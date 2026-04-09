<template>
  <div class="comment-section">
    <div class="comment-header">
      <h3>评论</h3>
      <span class="comment-count">{{ totalCount }}</span>
    </div>

    <!-- Top Input Area -->
    <div class="comment-send" v-if="isLoggedIn">
      <el-avatar :size="48" :src="userAvatar" class="user-face">
        <template #default><el-icon><UserFilled /></el-icon></template>
      </el-avatar>
      <div class="textarea-container">
        <el-input
          v-model="mainContent"
          type="textarea"
          :rows="3"
          placeholder="发一条友善的评论"
          resize="none"
          class="comment-input"
          maxlength="1000"
          show-word-limit
        />
        <el-button 
          type="primary" 
          class="send-btn" 
          :loading="submitting" 
          :disabled="!mainContent.trim()"
          @click="handleSubmit(null)"
        >
          发布
        </el-button>
      </div>
    </div>
    <div class="login-tip" v-else>
      请 <router-link to="/login">登录</router-link> 后参与评论
    </div>

    <div 
      class="comment-list" 
      v-loading="loading"
      v-infinite-scroll="loadMore"
      :infinite-scroll-disabled="noMore || loading"
      :infinite-scroll-distance="10"
    >
      <div v-if="comments.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无评论，快来抢沙发吧~" :image-size="100" />
      </div>
      
      <div v-else class="comment-item" v-for="item in displayedComments" :key="item.id">
        <!-- Root Comment -->
        <div class="root-comment">
          <div class="user-face">
             <el-avatar :size="48" :src="item.user_avatar || ''" @error="() => true">
               <template #default><el-icon><UserFilled /></el-icon></template>
             </el-avatar>
          </div>
          <div class="con">
            <div class="user-name">{{ item.username }}</div>
            <div class="text">{{ item.content }}</div>
            <div class="info">
              <span class="time">{{ formatTime(item.created_at) }}</span>
              <span class="reply-btn" @click="toggleReply(item.id, item.id)">回复</span>
            </div>
            
            <!-- Reply Input (Root Level) -->
            <div class="reply-box" v-if="replyBoxId === item.id">
               <el-input
                v-model="replyContent"
                type="textarea"
                :rows="2"
                :placeholder="`回复 @${item.username} :`"
                resize="none"
                class="reply-input"
              />
              <div class="reply-actions">
                 <el-button size="small" @click="replyBoxId = null">取消</el-button>
                 <el-button 
                   type="primary" 
                   size="small" 
                   :loading="submitting"
                   :disabled="!replyContent.trim()"
                   @click="handleSubmit(item.id, item.id)"
                 >
                   发布
                 </el-button>
              </div>
            </div>
          </div>
        </div>

        <!-- Replies (Nested) -->
        <div class="reply-list" v-if="item.replies && item.replies.length > 0">
           <div class="reply-item" v-for="reply in item.replies" :key="reply.id">
              <div class="reply-face">
                 <el-avatar :size="24" :src="reply.user_avatar || ''">
                    <template #default><el-icon><UserFilled /></el-icon></template>
                 </el-avatar>
              </div>
              <div class="reply-con">
                 <div class="user-name">
                    {{ reply.username }}
                 </div>
                 <span class="text">
                    <!-- Optional: if replying to sub-comment, maybe show "Reply @xxx" logic if backend supports it. 
                         For now just show content -->
                    {{ reply.content }}
                 </span>
                 <div class="info">
                    <span class="time">{{ formatTime(reply.created_at) }}</span>
                    <!-- We pass the ROOT ID (item.id) as the second arg so we know where to push the result -->
                    <span class="reply-btn" @click="toggleReply(reply.id, item.id)">回复</span>
                 </div>

                 <!-- Reply Input (Nested Level) -->
                 <div class="reply-box" v-if="replyBoxId === reply.id">
                    <el-input
                      v-model="replyContent"
                      type="textarea"
                      :rows="2"
                      :placeholder="`回复 @${reply.username} :`"
                      resize="none"
                      class="reply-input"
                    />
                    <div class="reply-actions">
                      <el-button size="small" @click="replyBoxId = null">取消</el-button>
                      <el-button 
                        type="primary" 
                        size="small" 
                        :loading="submitting"
                        :disabled="!replyContent.trim()"
                        @click="handleSubmit(reply.id, item.id)" 
                      >
                        发布
                      </el-button>
                    </div>
                 </div>
              </div>
           </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { UserFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getComments, postComment, type Comment } from '@/api/comment'

const props = defineProps<{
  resourceId: string | number
}>()

const comments = ref<Comment[]>([])
const displayedComments = ref<Comment[]>([])
const page = ref(1)
const pageSize = 10
const noMore = computed(() => displayedComments.value.length >= comments.value.length)

const loading = ref(false)
const submitting = ref(false)

// Inputs
const mainContent = ref('')
const replyContent = ref('')
const replyBoxId = ref<number | null>(null) // The ID of the comment we are replying TO
const currentRootId = ref<number | null>(null) // The ID of the root comment for the current reply action

// User info
const isLoggedIn = computed(() => !!localStorage.getItem('token'))
const userAvatar = ref('')

const totalCount = computed(() => {
  let count = comments.value.length
  comments.value.forEach(c => {
    if (c.replies) count += c.replies.length
  })
  return count
})

const formatTime = (isoString: string) => {
  if (!isoString) return ''
  const date = new Date(isoString)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 2592000000) return `${Math.floor(diff / 86400000)}天前`
  
  const Y = date.getFullYear() + '-'
  const M = (date.getMonth()+1 < 10 ? '0'+(date.getMonth()+1) : date.getMonth()+1) + '-'
  const D = (date.getDate() < 10 ? '0'+date.getDate() : date.getDate()) + ' '
  const h = (date.getHours() < 10 ? '0'+date.getHours() : date.getHours()) + ':'
  const m = (date.getMinutes() < 10 ? '0'+date.getMinutes() : date.getMinutes())
  return Y+M+D+h+m
}

const fetchComments = async () => {
  if (!props.resourceId) return
  loading.value = true
  try {
    const res = await getComments(props.resourceId)
    if (res.status) {
      comments.value = res.data
      page.value = 1
      displayedComments.value = comments.value.slice(0, pageSize)
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

// targetId: the comment being replied to
// rootId: the top-level parent (for UI update purposes)
const toggleReply = (targetId: number, rootId: number) => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    return
  }
  if (replyBoxId.value === targetId) {
    replyBoxId.value = null
    currentRootId.value = null
  } else {
    replyBoxId.value = targetId
    currentRootId.value = rootId
    replyContent.value = ''
  }
}

const handleSubmit = async (parentId: number | null, rootId: number | null = null) => {
  if (!isLoggedIn.value) {
     ElMessage.warning('请先登录')
     return
  }
  
  const content = parentId ? replyContent.value : mainContent.value
  if (!content.trim()) return

  submitting.value = true
  try {
    const res = await postComment(props.resourceId, {
      content: content,
      parent_id: parentId
    })

    if (res.status) {
      ElMessage.success('评论成功')
      const newComment = res.data
      
      if (!parentId) {
        // Root comment
        comments.value.unshift(newComment) // Newest on top or bottom? Bilibili usually puts user comment on top temporarily or re-sorts.
        // If the list is chronological, it should be at the end.
        // But for better UX, showing it immediately at top or bottom is fine.
        // Let's assume chronological (oldest first) is standard for comments, but user posted is "newest".
        // Let's push to end if we want chronological.
        comments.value.push(newComment)
        // Refresh display
        displayedComments.value = comments.value.slice(0, page.value * pageSize)
        
        mainContent.value = ''
      } else {
        // Reply
        // We need to find the root comment to update its replies list
        const rId = rootId || parentId
        const root = comments.value.find(c => c.id === rId)
        if (root) {
           if (!root.replies) root.replies = []
           root.replies.push(newComment)
        }
        
        replyBoxId.value = null
        currentRootId.value = null
        replyContent.value = ''
      }
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('发布失败')
  } finally {
    submitting.value = false
  }
}

watch(() => props.resourceId, (val) => {
  if (val) fetchComments()
})

onMounted(() => {
  const userInfoStr = localStorage.getItem('userInfo')
  if (userInfoStr) {
     try {
       const u = JSON.parse(userInfoStr)
       userAvatar.value = u.avatar_url || u.avatar || ''
     } catch(e) {
       console.error(e)
     }
  }
  fetchComments()
})

const loadMore = () => {
  if (noMore.value) return
  page.value++
  const nextBatch = comments.value.slice(0, page.value * pageSize)
  displayedComments.value = nextBatch
}
</script>

<style scoped>
.comment-section {
  padding-bottom: 40px;
}

.comment-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.comment-header h3 {
  font-size: 20px;
  margin: 0;
  font-weight: 500;
  color: #18191c;
}

.comment-count {
  font-size: 14px;
  color: #9499a0;
}

/* Send Area */
.comment-send {
  display: flex;
  gap: 16px;
  margin-bottom: 30px;
}

.textarea-container {
  flex: 1;
  position: relative;
}

.comment-input :deep(.el-textarea__inner) {
  background-color: #f1f2f3;
  border: 1px solid #f1f2f3;
  border-radius: 6px;
  padding: 12px;
  transition: all 0.2s;
  font-family: inherit;
}

.comment-input :deep(.el-textarea__inner):focus {
  background-color: #fff;
  border-color: #c0c4cc;
}

.send-btn {
  margin-top: 10px;
  width: 80px;
  height: 32px;
  float: right;
}

.login-tip {
  text-align: center;
  padding: 30px;
  background: #f8f8f8;
  border-radius: 8px;
  color: #9499a0;
  font-size: 14px;
  margin-bottom: 20px;
}

/* List */
.comment-list {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.root-comment {
  display: flex;
  gap: 16px;
}

.user-face {
  flex-shrink: 0;
  cursor: pointer;
}

.con {
  flex: 1;
}

.user-name {
  font-size: 13px;
  color: #61666d;
  font-weight: 500;
  margin-bottom: 8px;
  cursor: pointer;
}

.text {
  font-size: 15px;
  color: #18191c;
  line-height: 24px;
  margin-bottom: 8px;
  white-space: pre-wrap;
  word-break: break-all;
}

.info {
  display: flex;
  align-items: center;
  gap: 20px;
  font-size: 12px;
  color: #9499a0;
  margin-bottom: 10px;
}

.reply-btn {
  cursor: pointer;
}

.reply-btn:hover {
  color: #00aeec;
}

/* Reply List (Bilibili Style: Grey Background) */
.reply-list {
  margin-left: 64px; /* Align with content */
  margin-top: 10px;
  background: #f9f9f9;
  padding: 16px;
  border-radius: 4px;
}

.reply-item {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.reply-item:last-child {
  margin-bottom: 0;
}

.reply-face {
  flex-shrink: 0;
}

.reply-con {
  flex: 1;
}

.reply-con .text {
  font-size: 14px;
}

/* Reply Input Box */
.reply-box {
  margin-top: 16px;
  margin-bottom: 16px;
  animation: fadeIn 0.3s;
}

.reply-input :deep(.el-textarea__inner) {
  min-height: 60px;
}

.reply-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 8px;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
