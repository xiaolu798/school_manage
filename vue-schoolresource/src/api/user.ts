import request from '@/utils/request'

export interface UserProfile {
  username: string
  email: string
  role: 'student' | 'teacher' | 'admin'
  avatar_url: string
  college: string | null
  major: string | null
  contact: string | null
}

export interface UpdateProfileData {
  email?: string
  college?: string
  major?: string
  contact?: string
  // Add other editable fields if necessary
}

export interface APIResponse<T> {
  status: boolean
  msg?: string
  data: T
}

export const getUserProfile = () => {
  return request<APIResponse<UserProfile>, APIResponse<UserProfile>>({
    url: '/api/profile/',
    method: 'GET',
  })
}

export const updateUserProfile = (data: UpdateProfileData) => {
  return request<APIResponse<UserProfile>, APIResponse<UserProfile>>({
    url: '/api/profile/',
    method: 'POST',
    data,
  })
}

export const uploadAvatar = (formData: FormData) => {
  return request<{ status: boolean; msg: string; url: string }, { status: boolean; msg: string; url: string }>({
    url: '/api/avatar/',
    method: 'POST',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
}
