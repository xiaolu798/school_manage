import request from '@/utils/request'

export interface Comment {
  id: number
  username: string
  user_avatar: string | null
  content: string
  created_at: string
  replies: Comment[]
}

export interface CommentResponse {
  status: boolean
  data: Comment[]
}

export interface PostCommentResponse {
  status: boolean
  data: Comment
  msg?: string
}

export const getComments = (resourceId: string | number) => {
  return request.get<unknown, CommentResponse>(`/comments/api/comment/${resourceId}/`)
}

export const postComment = (resourceId: string | number, data: { content: string; parent_id?: number | null }) => {
  return request.post<unknown, PostCommentResponse>(`/comments/api/comment/${resourceId}/`, data)
}
