import request from '@/utils/request'

export interface FavoriteItem {
  id: number
  resource: number
  resource_name: string
  resource_image: string
  created_at: string
}

export interface LikeItem {
  id: number
  resource_id: number
  resource_name: string
  resource_image: string
  created_at: string
}

export interface FavoriteResponse {
  status: boolean
  action: 'favorite' | 'unfavorite'
  msg: string
}

export interface LikeResponse {
  status: boolean
  action: 'like' | 'unlike'
  msg: string
}

export const toggleFavorite = (resourceId: number | string) => {
  return request<FavoriteResponse, FavoriteResponse>({
    url: '/api/favorite/apply',
    method: 'POST',
    data: { resource_id: resourceId },
  })
}

export const getMyFavorites = () => {
  return request<{ status: boolean; data: FavoriteItem[] }, { status: boolean; data: FavoriteItem[] }>({
    url: '/api/favorite/list',
    method: 'GET',
  })
}

export const toggleLike = (resourceId: number | string) => {
  return request<LikeResponse, LikeResponse>({
    url: '/api/like/change',
    method: 'POST',
    data: { resource_id: resourceId },
  })
}

export const getMyLikes = () => {
  return request<{ status: boolean; data: LikeItem[] }, { status: boolean; data: LikeItem[] }>({
    url: '/api/like/list',
    method: 'GET',
  })
}
