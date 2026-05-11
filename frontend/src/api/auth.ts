import { apiClient } from './client'
import { LoginForm } from '../types'

export interface LoginResponse {
  user: {
    id: number
    email: string
    firstName: string
    lastName: string
    role: 'super_admin' | 'business_owner' | 'staff'
    isActive: boolean
  }
  token: string
  refreshToken: string
}

export const authApi = {
  login: async (data: LoginForm): Promise<LoginResponse> => {
    return apiClient.post('/auth/login', data)
  },

  logout: async (): Promise<void> => {
    return apiClient.post('/auth/logout')
  },

  refresh: async (refreshToken: string): Promise<{ token: string }> => {
    return apiClient.post('/auth/refresh', { refreshToken })
  },

  forgotPassword: async (email: string): Promise<{ message: string }> => {
    return apiClient.post('/auth/forgot-password', { email })
  },

  resetPassword: async (token: string, password: string): Promise<{ message: string }> => {
    return apiClient.post('/auth/reset-password', { token, password })
  },
}