// API Response types
export interface ApiResponse<T = any> {
  success: boolean
  data: T
  message?: string
  pagination?: {
    page: number
    limit: number
    total: number
    pages: number
  }
}

export interface ApiError {
  success: false
  error: string
  details?: any
}

// User types
export interface User {
  id: number
  email: string
  firstName: string
  lastName: string
  role: 'super_admin' | 'business_owner' | 'staff'
  isActive: boolean
  lastLogin?: string
  createdAt: string
  updatedAt: string
}

// Customer types
export interface Customer {
  id: number
  firstName: string
  lastName: string
  mobile: string
  customerTypeId?: number
  birthDate?: string
  gender?: 'male' | 'female' | 'other'
  city?: string
  tags?: string[]
  description?: string
  totalSpending: number
  purchaseCount: number
  loyaltyPoints: number
  currentTierId?: number
  createdAt: string
  updatedAt: string
  deletedAt?: string
}

export interface CustomerType {
  id: number
  name: string
  isCustom: boolean
  createdAt: string
}

// Purchase types
export interface Purchase {
  id: number
  customerId: number
  amount: number
  purchaseDate: string
  description?: string
  invoiceNumber?: string
  staffName?: string
  branch?: string
  createdAt: string
}

// Loyalty types
export interface LoyaltyRule {
  id: number
  name: string
  ruleType: 'per_amount' | 'fixed' | 'event' | 'manual' | 'count_based' | 'vip_multiplier'
  config: Record<string, any>
  priority: number
  isActive: boolean
  expirationDate?: string
  createdAt: string
  updatedAt: string
}

export interface CustomerTier {
  id: number
  name: string
  minSpending?: number
  minPurchases?: number
  pointsRequired?: number
  multiplier: number
  benefits?: string
  createdAt: string
}

// Dashboard types
export interface DashboardStats {
  totalCustomers: number
  totalPurchases: number
  totalRevenue: number
  totalPoints: number
  activeCustomers: number
  newCustomersThisMonth: number
}

export interface ChartData {
  labels: string[]
  datasets: {
    label: string
    data: number[]
    backgroundColor?: string
    borderColor?: string
  }[]
}

// Form types
export interface LoginForm {
  email: string
  password: string
}

export interface CustomerForm {
  firstName: string
  lastName: string
  mobile: string
  customerTypeId?: number
  birthDate?: string
  gender?: 'male' | 'female' | 'other'
  city?: string
  tags?: string[]
  description?: string
}

export interface PurchaseForm {
  customerId: number
  amount: number
  purchaseDate: string
  description?: string
  invoiceNumber?: string
  staffName?: string
  branch?: string
}

export interface LoyaltyRuleForm {
  name: string
  ruleType: LoyaltyRule['ruleType']
  config: Record<string, any>
  priority: number
  isActive: boolean
  expirationDate?: string
}