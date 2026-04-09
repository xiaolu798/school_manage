import request from '@/utils/request'

export interface Notification {
  id: number
  title: string
  content: string
  category: 'comment' | 'reply' | 'borrow' | 'remind' | 'return' | 'audit' | 'system'
  category_display: string
  sender_name: string | null
  sender_avatar: string
  related_id: number | null
  is_read: boolean
  created_time: string
}

export interface NotificationResponse {
  status: boolean
  data: Notification[]
  count?: number
  next?: string | null
  previous?: string | null
}

export interface UnreadCountResponse {
  status: boolean
  unread_count: number
}

export interface MarkReadResponse {
  status: boolean
  msg: string
}

// 获取通知列表
export const getNotifications = () => {
  return request.get<unknown, Notification[]>(`/api/notifications/list/`)
}

// 获取未读数量
export const getUnreadCount = () => {
  return request.get<unknown, UnreadCountResponse>(`/api/notifications/unread-count/`)
}

// 标记单条已读
export const markAsRead = (id: number) => {
  return request.post<unknown, MarkReadResponse>(`/api/notifications/read/${id}/`)
}

// 标记全部已读
export const markAllAsRead = () => {
  return request.post<unknown, MarkReadResponse>(`/api/notifications/read/`)
}
