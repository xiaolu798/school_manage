/**
 * Resource-related API helpers and types.
 *
 * Base URL: http://localhost:8000/api/v1
 */
import request from '@/utils/request'

export interface Resource {
  id: string | number
  name: string
  category: string
  unit: string
  status: string
  image: string
  createTime: string
  canBorrow: boolean
  views?: number
  is_favorited?: boolean
  is_liked?: boolean
  description?: string
}

export interface Category {
  id: string | number
  name: string
  icon?: string
  hasAI?: boolean
}

export interface Unit {
  id: string | number
  name: string
}

export interface SearchParams {
  keyword?: string
  category?: string
  page?: number
  pageSize?: number
}

export interface ApiResponse<T> {
  code?: number
  message?: string
  status?: boolean
  data: T
}

export interface DrfPaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ResourceCenterParams {
  keyword?: string
  category?: string | number
  sort?: 'latest' | 'hot'
  page?: number
  pageSize?: number
}

const BASE_URL = (import.meta.env.VITE_API_BASE_URL as string) || 'http://localhost:8000'

export const resolveImageUrl = (path: string | undefined): string => {
  const raw = (path ?? '').trim().replace(/^`+|`+$/g, '')
  if (!raw) return ''
  if (raw.startsWith('http://') || raw.startsWith('https://')) {
    return raw
  }
  
  // Handle paths that might already contain /media/ or not
  // Strategy: Ensure we point to BASE_URL/media/...
  
  const cleanPath = raw.startsWith('/') ? raw.slice(1) : raw
  const baseUrlClean = BASE_URL.endsWith('/') ? BASE_URL.slice(0, -1) : BASE_URL
  
  // Replace backslashes with forward slashes for Windows paths
  const normalizedPath = cleanPath.replace(/\\/g, '/')

  if (normalizedPath.startsWith('media/')) {
    return `${baseUrlClean}/${normalizedPath}`
  }
  
  return `${baseUrlClean}/media/${normalizedPath}`
}

const normalizeResource = (item: Record<string, unknown>): Resource => {
  // can_borrow logic from backend
  const canBorrow = item.can_borrow as boolean
  // FIXED: Status text mapping (using unicode escapes to avoid encoding issues on Windows)
  // \u53ef\u501f = ??
  // \u4e0d\u53ef\u501f = ???
  const status = canBorrow ? '\u53ef\u501f' : '\u4e0d\u53ef\u501f'

  // Category mapping
  let category = ''
  if (item.category_info && typeof item.category_info === 'object' && 'name' in item.category_info) {
    category = String((item.category_info as Record<string, unknown>).name)
  } else if (typeof item.category_name === 'string') {
    category = item.category_name
  }

  // Unit mapping
  let unit = ''
  if (item.unit_info && typeof item.unit_info === 'object' && 'name' in item.unit_info) {
    unit = String((item.unit_info as Record<string, unknown>).name)
  }

  return {
    id: (item.id as string | number | undefined) ?? '',
    name: (item.name as string | undefined) || '',
    category,
    unit,
    status,
    image: resolveImageUrl((item.image_url ?? item.image) as string | undefined),
    createTime: (item.created_time as string | undefined) || '',
    canBorrow,
    views: typeof item.views === 'number' ? item.views : 0
  }
}

export const getResourceCenterList = async (
  params: ResourceCenterParams
): Promise<DrfPaginatedResponse<Resource>> => {
  const url = '/resources/'
  const response = await request<DrfPaginatedResponse<Record<string, unknown>>, DrfPaginatedResponse<Record<string, unknown>>>({
    url,
    method: 'get',
    params: {
      page: params.page ?? 1,
      page_size: params.pageSize ?? 4,
      keyword: params.keyword,
      category_id: params.category,
    }
  })
  
  const data = response
  return {
    ...data,
    results: Array.isArray(data.results) ? data.results.map(normalizeResource) : [],
  }
}

export const getResourceCategories = async (): Promise<Category[]> => {
  const url = '/resources/categories/'
  const response = await request<{ status: boolean; data: Category[] } | Category[], { status: boolean; data: Category[] } | Category[]>({
    url,
    method: 'get'
  })
  const data = response
  
  if ('data' in data && Array.isArray(data.data)) {
    return data.data
  }
  if (Array.isArray(data)) {
    return data
  }
  return []
}

export const getResourceUnits = async (): Promise<Unit[]> => {
  const url = '/resources/unit/'
  const response = await request<{ status: boolean; data: Unit[] } | Unit[], { status: boolean; data: Unit[] } | Unit[]>({
    url,
    method: 'get'
  })
  const data = response

  if ('data' in data && Array.isArray(data.data)) {
    return data.data
  }
  if (Array.isArray(data)) {
    return data
  }
  return []
}

export interface UploadedResource {
  id: string | number
  name: string
  image: string
  category: string | number
  category_name: string
  unit: string | number
  unit_name: string
  owner: string | number
  owner_name: string
  can_borrow: boolean
  views: number
  description: string | null
  created_time: string
}

const normalizeUploadedResource = (item: Record<string, unknown>): UploadedResource => {
  const descriptionRaw = item.description
  return {
    id: (item.id as string | number | undefined) ?? '',
    name: (item.name as string | undefined) || '',
    image: resolveImageUrl((item.image_url ?? item.image) as string | undefined),
    category: (item.category as string | number | undefined) ?? '',
    category_name: typeof item.category_name === 'string' ? item.category_name : '',
    unit: (item.unit as string | number | undefined) ?? '',
    unit_name: typeof item.unit_name === 'string' ? item.unit_name : '',
    owner: (item.owner as string | number | undefined) ?? '',
    owner_name: typeof item.owner_name === 'string' ? item.owner_name : '',
    can_borrow: item.can_borrow === true,
    views: typeof item.views === 'number' ? item.views : 0,
    description: typeof descriptionRaw === 'string' ? descriptionRaw : null,
    created_time: typeof item.created_time === 'string' ? item.created_time : ''
  }
}

export interface UploadMyResourcesResponse {
  status: 'success' | 'partial_success' | string
  data: UploadedResource[]
  errors: string[]
}

export interface PredictionResult {
  status: string
  suggest_id: number | string
  label: string
  confidence: number
}

export const predictResourceCategory = async (file: File): Promise<PredictionResult | null> => {
  const formData = new FormData()
  formData.append('image', file)

  try {
    const response = await request<{ status: string; data: PredictionResult } | PredictionResult, { status: string; data: PredictionResult } | PredictionResult>({
      url: '/api/upload/predict/',
      method: 'POST',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    
    // The backend returns { status: "success", suggest_id: 1, label: "book", confidence: 0.99 } directly
    // Or it might be wrapped depending on request.ts interceptor
    
    const data = response as unknown as Record<string, unknown>
    
    if (data.suggest_id !== undefined) {
      return data as unknown as PredictionResult
    }
    
    if (data.data && typeof data.data === 'object') {
       const inner = data.data as Record<string, unknown>
       if (inner.suggest_id !== undefined) {
         return inner as unknown as PredictionResult
       }
    }
    
    return null
  } catch (e) {
    console.error('Prediction failed', e)
    return null
  }
}

export const uploadMyResources = async (formData: FormData): Promise<UploadMyResourcesResponse> => {
  const res = await request<UploadMyResourcesResponse, UploadMyResourcesResponse>({
    url: '/api/upload/',
    method: 'POST',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })

  return {
    status: res.status,
    data: Array.isArray(res.data) ? res.data.map((i) => normalizeUploadedResource(i as unknown as Record<string, unknown>)) : [],
    errors: Array.isArray(res.errors) ? res.errors.map(String) : []
  }
}

export const getMyUploads = async (): Promise<UploadedResource[]> => {
  const url = '/api/upload/my-list/'
  const response = await request<{ status: boolean; data: UploadedResource[] } | UploadedResource[], { status: boolean; data: UploadedResource[] } | UploadedResource[]>({
    url,
    method: 'get'
  })
  const data = response
  // Backend returns a direct list: Response(serializer.data)
  if (Array.isArray(data)) {
    return data.map((i) => normalizeUploadedResource(i as unknown as Record<string, unknown>))
  }
  // Fallback if wrapped
  if ('data' in data && Array.isArray(data.data)) {
    return data.data.map((i) => normalizeUploadedResource(i as unknown as Record<string, unknown>))
  }
  return []
}

export const deleteMyResource = async (id: string | number): Promise<{ status: string; message: string }> => {
  const url = `/api/upload/my-list/${id}/`
  return request<{ status: string; message: string }, { status: string; message: string }>({
    url,
    method: 'delete'
  })
}

export interface ResourceDetailResult {
  detail: Resource
  recommendations: Resource[]
}

export const getResourceDetail = async (id: string | number): Promise<ResourceDetailResult> => {
  const url = `/resources/${id}/`
  const response = await request<{ 
    status: boolean; 
    data: Record<string, unknown>;
    recommendations?: Record<string, unknown>[] 
  }, { 
    status: boolean; 
    data: Record<string, unknown>;
    recommendations?: Record<string, unknown>[] 
  }>({
    url,
    method: 'get'
  })
  
  // Handle wrapped response { status: true, data: { ... }, recommendations: [...] }
  // The request interceptor returns response.data, which is our object
  const data = response.data || {}
  const recommendations = response.recommendations || []
  
  return {
    detail: normalizeResource(data),
    recommendations: Array.isArray(recommendations) ? recommendations.map(normalizeResource) : []
  }
}

// Keeping these for compatibility with other components if they use them, 
// but implementing with empty/mock to avoid errors if they are still imported.
// The user didn't ask to remove them, just focused on Resource Center.
export const getLatestResources = async (): Promise<Resource[]> => {
  try {
    const response = await getResourceCenterList({
      page: 1,
      pageSize: 8,
      sort: 'latest'
    })
    return response.results
  } catch (e) {
    console.error('Failed to fetch latest resources', e)
    return []
  }
}
export const getHotResources = async (): Promise<Resource[]> => {
  const url = '/resources/hot/'
  const response = await request<{ status: boolean; data: Record<string, unknown>[] }, { status: boolean; data: Record<string, unknown>[] }>({
    url,
    method: 'get'
  })
  
  const data = response
  if ('status' in data && data.status && Array.isArray(data.data)) {
      return data.data.map(normalizeResource)
  }
  return []
}
export const getCategories = async (): Promise<Category[]> => {
   return []
}
export interface RecommendationParams {
  user_id?: string | number
  limit?: number
  algorithm?: string
}

export const searchResources = async (_params: SearchParams): Promise<ApiResponse<{ resources: Resource[]; total: number }>> => {
    void _params
    return { data: { resources: [], total: 0 } }
}

export const getRecommendations = async (_params: RecommendationParams): Promise<ApiResponse<{ recommendations: Resource[] }>> => {
    void _params
    return { data: { recommendations: [] } }
}

export const borrowResource = async (id: string | number, data: { duration: number; reason: string }): Promise<ApiResponse<unknown>> => {
  return request<ApiResponse<unknown>, ApiResponse<unknown>>({
    url: `/resources/${id}/apply/`,
    method: 'POST',
    data,
  })
}
