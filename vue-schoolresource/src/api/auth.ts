import request from '@/utils/request'

export interface LoginData {
  email: string
  password?: string
}

export interface RegisterData {
  username: string
  password?: string
  confirmPassword?: string
  email: string
  role: 'student' | 'teacher'
  major?: string
  college?: string
}

export interface AuthResponseData {
  access: string
  refresh: string
  user_id: number
  username: string
  role: string
}

export interface AuthResponse {
  status: boolean
  msg?: string
  message?: string
  data: AuthResponseData
}

export const login = (data: LoginData) => {
  return request<AuthResponse, AuthResponse>({
    url: '/api/login/',
    method: 'POST',
    data,
  })
}

export const register = (data: RegisterData) => {
  return request<AuthResponse, AuthResponse>({
    url: '/api/register/',
    method: 'POST',
    data,
  })
}
