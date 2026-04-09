<template>
  <div class="upload-page-container">
    <HeaderNav />
    
    <div class="page-content">
      <div class="upload-card">
        <h2 class="card-title">上传资源</h2>
        <p class="card-subtitle">分享你的校园资源，让更多人受益</p>

        <div class="upload-form">
          <el-upload
            ref="resourceUploadRef"
            v-model:file-list="uploadFileList"
            action=""
            list-type="picture-card"
            multiple
            :auto-upload="false"
            :limit="4"
            accept="image/*"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            :on-exceed="handleFileExceed"
          >
            <el-icon><Upload /></el-icon>
          </el-upload>
          <div class="upload-tip">
            支持 JPG/PNG 格式，单次最多上传 4 张
          </div>
        </div>

        <div v-if="uploadRows.length > 0" class="upload-list-editor">
          <div class="editor-header">
            <span class="editor-title">图片信息编辑</span>
            <el-button 
              v-if="uploadRows.length > 1" 
              type="primary" 
              link 
              @click="syncFirstToAll"
            >
              同步第一张配置到全部
            </el-button>
          </div>
          
          <el-table :data="uploadRows" style="width: 100%" border>
            <el-table-column label="预览" width="100">
              <template #default="{ row }">
                <el-image 
                  style="width: 80px; height: 80px; border-radius: 4px;"
                  :src="row.file.url" 
                  fit="cover" 
                />
              </template>
            </el-table-column>
            <el-table-column label="名称" width="180">
              <template #default="{ row }">
                <el-input v-model="row.name" placeholder="请输入名称" />
              </template>
            </el-table-column>
            <el-table-column label="分类" width="160">
              <template #default="{ row }">
                <el-select
                  v-model="row.category_id"
                  placeholder="选择分类"
                  filterable
                  style="width: 100%"
                >
                  <el-option v-for="c in categoryOptions" :key="String(c.id)" :label="c.name" :value="String(c.id)" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="单位" width="160">
              <template #default="{ row }">
                <el-select
                  v-model="row.unit_id"
                  placeholder="选择单位"
                  filterable
                  style="width: 100%"
                >
                  <el-option v-for="u in unitOptions" :key="String(u.id)" :label="u.name" :value="String(u.id)" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="可借" width="90">
              <template #default="{ row }">
                <el-switch v-model="row.can_borrow" />
              </template>
            </el-table-column>
            <el-table-column label="描述" min-width="220">
              <template #default="{ row }">
                <el-input v-model="row.description" placeholder="可选" />
              </template>
            </el-table-column>
          </el-table>

          <div class="upload-actions">
            <el-button @click="resetUploadForm">重置</el-button>
            <el-button type="primary" :loading="submittingUploads" @click="submitUploads">提交上传</el-button>
          </div>
        </div>

        <div v-if="uploadErrors.length" class="upload-errors">
          <el-alert title="部分图片上传失败" type="warning" show-icon :closable="false">
            <template #default>
              <ul class="error-list">
                <li v-for="(e, idx) in uploadErrors" :key="idx">{{ e }}</li>
              </ul>
            </template>
          </el-alert>
        </div>

        <div v-if="uploadedResources.length" class="upload-result">
          <h3 class="result-title">本次上传成功</h3>
          <div class="resource-grid">
            <div
              v-for="item in uploadedResources"
              :key="String(item.id)"
              class="resource-item"
              @click="router.push(`/resources/${item.id}`)"
            >
              <el-image :src="item.image" class="resource-img" fit="cover" />
              <div class="resource-info">
                <h3 class="resource-name">{{ item.name }}</h3>
                <span class="resource-time">{{ formatCreatedTime(item.created_time) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type UploadFile, type UploadFiles, type UploadInstance, type UploadUserFile } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'
import HeaderNav from '@/components/home/HeaderNav.vue'
import { getResourceCategories, getResourceUnits, uploadMyResources, predictResourceCategory, type Category, type Unit, type UploadedResource } from '@/api/resource'

const router = useRouter()
const resourceUploadRef = ref<UploadInstance>()
const uploadFileList = ref<UploadUserFile[]>([])
const submittingUploads = ref(false)
const uploadedResources = ref<UploadedResource[]>([])
const uploadErrors = ref<string[]>([])
const categoryOptions = ref<Category[]>([])
const unitOptions = ref<Unit[]>([])
const uploadMetaLoaded = ref(false)
const predicting = ref<Map<string, boolean>>(new Map())

interface UploadRow {
  uid: string
  file: UploadUserFile
  name: string
  description: string
  category_id: string
  unit_id: string
  can_borrow: boolean
  ai_label?: string
  confidence?: number
}

const uploadRows = ref<UploadRow[]>([])

const syncUploadRows = async (files: UploadUserFile[]) => {
  const existing = new Map(uploadRows.value.map((r) => [r.uid, r]))
  
  const newRows: UploadRow[] = []
  
  for (const file of files) {
    const uid = String(file.uid ?? file.name)
    const prev = existing.get(uid)
    if (prev) {
      newRows.push({ ...prev, file, uid })
      continue
    }
    
    // New file
    const row: UploadRow = {
      uid,
      file,
      name: file.name || '',
      description: '',
      category_id: '',
      unit_id: '',
      can_borrow: true,
    }
    newRows.push(row)
    
    // Trigger prediction for new file
    if (file.raw && !predicting.value.has(uid)) {
      predicting.value.set(uid, true)
      // Start prediction asynchronously
      predictRow(row, uid)
    }
  }
  
  uploadRows.value = newRows
}

const predictRow = async (originalRow: UploadRow, uid: string) => {
   try {
     const result = await predictResourceCategory(originalRow.file.raw as File)
     console.log('Prediction result:', result) // Debug log
     if (result) {
        // Find the reactive row in the current list to ensure UI updates
        // originalRow is the plain object created before reactivity was set up
        const reactiveRow = uploadRows.value.find(r => r.uid === uid)
        if (!reactiveRow) {
          console.warn('Reactive row not found for prediction update', uid)
          return
        }

        // Ensure category_id is a string to match el-select options
        // Backend returns suggest_id as number (e.g. 1), we convert to "1"
        const suggestIdStr = String(result.suggest_id)
        console.log('Setting category_id to:', suggestIdStr) // Debug log
        
        // Verify if the category exists in options
        const exists = categoryOptions.value.some(c => String(c.id) === suggestIdStr)
        if (!exists) {
           console.warn(`Predicted category ID ${suggestIdStr} not found in options`, categoryOptions.value)
        }
        
        reactiveRow.category_id = suggestIdStr
        reactiveRow.ai_label = result.label
        reactiveRow.confidence = result.confidence
        if (!reactiveRow.description) {
           reactiveRow.description = `AI 智能识别: ${result.label} (置信度: ${(result.confidence * 100).toFixed(1)}%)`
        }
        ElMessage.success(`图片 ${reactiveRow.name} 已自动识别为: ${result.label}`)
     }
   } catch (e) {
     console.error('Prediction error:', e)
   } finally {
     predicting.value.delete(uid)
   }
}

const syncFirstToAll = () => {
  if (uploadRows.value.length < 2) return
  const first = uploadRows.value[0]
  if (!first) return
  
  if (!first.category_id && !first.unit_id) {
    ElMessage.warning('请先填写第一张图片的分类或单位')
    return
  }
  
  for (let i = 1; i < uploadRows.value.length; i++) {
    const row = uploadRows.value[i]
    if (row) {
      row.category_id = first.category_id
      row.unit_id = first.unit_id
      row.can_borrow = first.can_borrow
    }
  }
  ElMessage.success('已同步配置到所有图片')
}

const handleFileChange = (_uploadFile: UploadFile, uploadFiles: UploadFiles) => {
  uploadFileList.value = uploadFiles as unknown as UploadUserFile[]
  syncUploadRows(uploadFileList.value)
  // Ensure meta data is loaded when user starts interacting
  prepareUploadMeta()
}

const handleFileRemove = (_uploadFile: UploadFile, uploadFiles: UploadFiles) => {
  uploadFileList.value = uploadFiles as unknown as UploadUserFile[]
  syncUploadRows(uploadFileList.value)
}

const handleFileExceed = () => {
  ElMessage.warning('一次最多只能上传 4 张图片')
}

const resetUploadForm = () => {
  uploadedResources.value = []
  uploadErrors.value = []
  uploadFileList.value = []
  uploadRows.value = []
  resourceUploadRef.value?.clearFiles()
}

const prepareUploadMeta = async () => {
  // Reload if not loaded OR if loaded but categories are empty (retry logic)
  if (uploadMetaLoaded.value && categoryOptions.value.length > 0) return
  
  try {
    const [cats, units] = await Promise.all([getResourceCategories(), getResourceUnits()])
    console.log('Categories loaded:', cats) // Debug log
    if (cats.length > 0) {
      categoryOptions.value = cats
    } else {
      // Fallback categories if API returns empty
      categoryOptions.value = [
        { id: 1, name: '书籍资料' },
        { id: 2, name: '电子产品' },
        { id: 3, name: '公共设施' },
        { id: 4, name: '其他资源' }
      ]
    }
    unitOptions.value = units
    uploadMetaLoaded.value = true
  } catch (e) {
    console.error('Failed to load upload meta:', e)
    // Fallback on error
    categoryOptions.value = [
      { id: 1, name: '书籍资料' },
      { id: 2, name: '电子产品' },
      { id: 3, name: '公共设施' },
      { id: 4, name: '其他资源' }
    ]
    uploadMetaLoaded.value = true
  }
}

const submitUploads = async () => {
  if (submittingUploads.value) return

  if (!uploadRows.value.length) {
    ElMessage.warning('请选择要上传的图片')
    return
  }
  if (uploadRows.value.length > 4) {
    ElMessage.warning('一次最多只能上传 4 张图片')
    return
  }

  for (let i = 0; i < uploadRows.value.length; i++) {
    const row = uploadRows.value[i]
    if (!row) {
      ElMessage.warning('图片列表异常，请重新选择')
      return
    }
    if (!row.category_id || !row.unit_id) {
      ElMessage.warning(`请为第 ${i + 1} 张图片选择分类和单位`)
      return
    }
    if (!row.file.raw) {
      ElMessage.warning(`第 ${i + 1} 张图片文件无效，请重新选择`)
      return
    }
  }

  const formData = new FormData()
  uploadRows.value.forEach((row) => {
    const raw = row.file.raw as File
    formData.append('images', raw)
    formData.append('names', row.name || raw.name)
    formData.append('descriptions', row.description || '')
    formData.append('category_ids', row.category_id)
    formData.append('unit_ids', row.unit_id)
    formData.append('can_borrows', String(row.can_borrow))
  })

  submittingUploads.value = true
  uploadedResources.value = []
  uploadErrors.value = []
  try {
    const res = await uploadMyResources(formData)
    uploadedResources.value = res.data
    uploadErrors.value = res.errors

    if (res.status === 'success') {
      ElMessage.success('上传成功')
      // Reset form after successful upload (keep results visible)
      uploadFileList.value = []
      uploadRows.value = []
      resourceUploadRef.value?.clearFiles()
    } else if (res.status === 'partial_success') {
      ElMessage.warning('部分图片上传成功')
    } else {
      ElMessage.success('上传完成')
    }
  } catch (e) {
    void e
  } finally {
    submittingUploads.value = false
  }
}

const formatCreatedTime = (t: string) => {
  if (!t) return ''
  return t.includes('T') ? t.split('T')[0] : t
}

onMounted(() => {
  prepareUploadMeta()
})
</script>

<style scoped>
.upload-page-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.page-content {
  padding-top: 80px;
  max-width: 1200px;
  margin: 0 auto;
  padding-bottom: 40px;
}

.upload-card {
  background: white;
  border-radius: 8px;
  padding: 40px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}

.card-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
  text-align: center;
}

.card-subtitle {
  font-size: 14px;
  color: #909399;
  text-align: center;
  margin-bottom: 40px;
}

.upload-form {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 40px;
}

.upload-tip {
  margin-top: 12px;
  font-size: 12px;
  color: #909399;
}

.upload-list-editor {
  margin-top: 24px;
  border-top: 1px solid #ebeef5;
  padding-top: 24px;
}

.editor-header {
  margin-bottom: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.editor-title {
  font-weight: bold;
  color: #606266;
  font-size: 16px;
}

.upload-actions {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.upload-errors {
  margin-top: 24px;
}

.error-list {
  margin: 0;
  padding-left: 20px;
}

.upload-result {
  margin-top: 40px;
  border-top: 1px dashed #ebeef5;
  padding-top: 24px;
}

.result-title {
  font-size: 18px;
  color: #303133;
  margin-bottom: 20px;
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
}

.resource-item {
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.3s;
}

.resource-item:hover {
  transform: translateY(-5px);
}

.resource-img {
  width: 100%;
  height: 150px;
  display: block;
}

.resource-info {
  padding: 12px;
}

.resource-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.resource-time {
  font-size: 12px;
  color: #909399;
}
</style>