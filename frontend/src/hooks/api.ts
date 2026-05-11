import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import api from '../lib/api'
import toast from 'react-hot-toast'

// Auth hooks
export const useLogin = () => {
  return useMutation({
    mutationFn: async (credentials: { email: string; password: string }) => {
      const response = await api.post('/auth/login', credentials)
      return response.data as { user: any; token: string }
    },
    onSuccess: () => {
      toast.success('Login successful')
    },
    onError: (error: any) => {
      toast.error(error.message || 'ورود ناموفق')
    },
  })
}

export const useLogout = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      return api.post('/auth/logout')
    },
    onSuccess: () => {
      queryClient.clear()
      toast.success('خروج موفق')
    },
  })
}

// Customer hooks
export const useCustomers = (params?: any) => {
  return useQuery({
    queryKey: ['customers', params],
    queryFn: async () => {
      const response = await api.get('/customers', params)
      return response.data
    },
  })
}

export const useCustomer = (id: number) => {
  return useQuery({
    queryKey: ['customers', id],
    queryFn: async () => {
      const response = await api.get(`/customers/${id}`)
      return response.data
    },
    enabled: !!id,
  })
}

export const useCreateCustomer = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (customer: any) => {
      const response = await api.post('/customers', customer)
      return response.data as any
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      toast.success('Customer created successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.error || 'Failed to create customer')
    },
  })
}

export const useUpdateCustomer = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async ({ id, data }: { id: number; data: any }) => {
      const response = await api.put(`/customers/${id}`, data)
      return response.data as any
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      toast.success('Customer updated successfully')
    },
  })
}

export const useDeleteCustomer = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (id: number) => {
      const response = await api.delete(`/customers/${id}`)
      return response.data as any
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      toast.success('Customer deleted successfully')
    },
  })
}





// Purchase hooks
export const usePurchases = (params?: any) => {
  return useQuery({
    queryKey: ['purchases', params],
    queryFn: async () => {
      const response = await api.get('/purchases', params)
      return response.data
    },
  })
}

export const useCreatePurchase = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (purchase: any) => {
      const response = await api.post('/purchases', purchase)
      return response.data as any
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['purchases'] })
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      toast.success('Purchase registered successfully')
    },
  })
}

// Loyalty hooks
export const useLoyaltyRules = () => {
  return useQuery({
    queryKey: ['loyalty-rules'],
    queryFn: async () => {
      const response = await api.get('/loyalty/rules')
      return response.data
    },
  })
}

export const useCreateLoyaltyRule = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (rule: any) => {
      const response = await api.post('/loyalty/rules', rule)
      return response.data as any
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['loyalty-rules'] })
      toast.success('Loyalty rule created successfully')
    },
  })
}

// Dashboard hooks
export const useDashboardStats = () => {
  return useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await api.get('/dashboard/stats')
      return response.data
    },
  })
}

export const useDashboardCharts = () => {
  return useQuery({
    queryKey: ['dashboard-charts'],
    queryFn: async () => {
      const response = await api.get('/dashboard/charts')
      return response.data
    },
  })
}