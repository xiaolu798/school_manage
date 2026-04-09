import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  // 创建 axios 实例
  baseURL: (import.meta.env.VITE_API_BASE_URL as string) || 'http://localhost:8000',
  timeout: 5000,
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      // 按照 JWT 标准，在 Header 中添加 Authorization: Bearer token
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const res = response.data
    
    // 处理后端返回的逻辑错误: if not user_object: return Response({'status': False, 'msg': "..."})
    if (res && typeof res === 'object' && res.status === false) {
      let msg = res.message || res.msg || '未知错误'
      // 如果有 errors 字段，尝试提取第一个错误信息
      if (res.errors && typeof res.errors === 'object') {
        const keys = Object.keys(res.errors)
        if (keys.length > 0) {
           const firstKey = keys[0]
           if (firstKey) {
             const firstError = res.errors[firstKey]
             msg = Array.isArray(firstError) ? firstError[0] : String(firstError)
           }
        }
      }
      
      ElMessage.error(msg)
      return Promise.reject(new Error(msg))
    }
    
    return res
  },
  (error) => {
    if (error.response) {
      // 处理 401 Unauthorized (Token 过期或无效)
      if (error.response.status === 401) {
        ElMessage.error('登录过期，请重新登录')
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo') // 清除用户信息
        
        // 跳转到登录页
        window.location.href = '/login'
      } else if (error.response.status === 429) {
        // 429 请求过于频繁（限流）
        console.warn('请求被限流 (429):', error.response.data)
      } else {
        // 处理其他 HTTP 错误状态码 (如 400, 403, 500)
        let errorMsg = '请求失败'
        const resData = error.response.data
        
        if (resData && typeof resData === 'object') {
          // 优先检查 errors 字段 (Django REST Framework 常见格式)
          if (resData.errors && typeof resData.errors === 'object') {
             const keys = Object.keys(resData.errors)
             if (keys.length > 0) {
               const firstKey = keys[0]
               if (firstKey) {
                 const firstError = resData.errors[firstKey]
                 errorMsg = Array.isArray(firstError) ? firstError[0] : String(firstError)
               }
             } else {
               errorMsg = resData.detail || resData.message || resData.msg || resData.error || '请求失败'
             }
          } else {
             errorMsg = resData.detail || resData.message || resData.msg || resData.error || '请求失败'
          }
        } else if (typeof resData === 'string') {
          // 可能是 HTML 报错页面（如 500），打印到控制台以便调试
          console.error('Backend Error:', resData)
          if (error.response.status === 500) {
            errorMsg = '服务器内部错误 (500)，请查看后台日志'
          }
        }

        // 过滤一些不友好的系统错误信息
        if (typeof errorMsg === 'string') {
          if (errorMsg.includes('<bound method')) {
            errorMsg = '系统内部错误，请联系管理员'
          }
          if (/[\?]{3,}/.test(errorMsg)) {
            errorMsg = '服务器响应异常，请联系管理员'
          }
        }
        
        ElMessage.error(errorMsg)
      }
    } else {
      // 网络错误或请求被取消
      console.error('网络请求异常:', error)
      ElMessage.error('网络请求异常，请稍后重试')
    }
    return Promise.reject(error)
  }
)

export default request
