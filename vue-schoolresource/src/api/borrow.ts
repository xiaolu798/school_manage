import request from '@/utils/request'

export interface BorrowRecord {
  id: number
  // 后端 Serializer 字段
  resource_name: string
  resource_image: string
  resource_category?: string // 对应 Serializer 中的 resource_category
  status: 'pending' | 'approved' | 'borrowed' | 'returned' | 'rejected'
  status_text: string
  start_use_time: string
  expected_return_time: string
  apply_reason: string
  reject_reason: string | null
  ai_suggestion?: string | null

  // 前端兼容字段（部分可能已废弃，视后端返回值而定）
  resource_id?: number
  category_name?: string
  borrow_time?: string
  actual_return_time?: string | null
  return_time?: string | null
  duration?: number
}

export interface BorrowCounts {
  total: number
  pending: number
  approved: number
  borrowed: number
  returned: number
  rejected: number
}

export interface BorrowListParams {
  status?: string
  page?: number
  pageSize?: number
}

// 兼容两种返回格式：标准 DRF 分页 或 包装后的 { status: true, data: [...] }
export interface BorrowListResponse {
  // 可能是标准分页
  count?: number
  next?: string | null
  previous?: string | null
  results?: BorrowRecord[]
  
  // 也可能是包装格式
  status?: boolean
  data?: BorrowRecord[] | {
    count: number
    results: BorrowRecord[]
  }
}

export const getBorrowCounts = async (): Promise<BorrowCounts> => {
  const res = await request({
    url: '/api/borrow/my/counts/',
    method: 'get'
  }) as unknown as { status: boolean; data: BorrowCounts }
  return res.data
}

export const getMyBorrows = async (params: BorrowListParams = {}): Promise<{ count: number, results: BorrowRecord[] }> => {
  const res = await request({
    url: '/api/borrow/my/',
    method: 'get',
    params: {
      status: params.status,
      page: params.page,
      page_size: params.pageSize
    }
  }) as unknown as BorrowListResponse

  // 适配逻辑：处理不同的返回结构
  if (res.results) {
    // 标准 DRF 分页
    return { count: res.count || 0, results: res.results }
  } else if (res.status === true && Array.isArray(res.data)) {
    // { status: true, data: [...] } 格式
    return { count: res.data.length, results: res.data }
  } else if (res.data && !Array.isArray(res.data) && 'results' in res.data) {
    // { status: true, data: { count: ..., results: ... } }
    return { count: res.data.count, results: res.data.results }
  }
  
  return { count: 0, results: [] }
}

export const cancelBorrow = async (id: number): Promise<void> => {
  return request({
    url: `/api/borrow/my/${id}/`,
    method: 'delete'
  }) as unknown as void
}

export const confirmReceive = async (id: number): Promise<void> => {
  return request({
    url: `/api/borrow/take/${id}/`,
    method: 'post'
  }) as unknown as void
}

export const confirmReturn = async (id: number): Promise<void> => {
  return request({
    url: `/api/borrow/return/${id}/`,
    method: 'post'
  }) as unknown as void
}

export interface ApplyBorrowResponse {
  status: boolean
  msg: string
  data: BorrowRecord
}

export interface ApplyBorrowParams {
  resource_id: string | number
  apply_reason: string
  start_use_time: string
  expected_return_time: string
}

export const applyBorrow = async (data: ApplyBorrowParams): Promise<ApplyBorrowResponse> => {
  return request({
    url: '/api/borrow/apply/',
    method: 'post',
    data
  }) as unknown as ApplyBorrowResponse
}
