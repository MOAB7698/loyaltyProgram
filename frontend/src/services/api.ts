import { Customer, Purchase, LoyaltyRule, Tier } from '../types/loyalty'

// Mock data
const mockCustomers: Customer[] = [
  {
    id: '1',
    name: 'علی رضایی',
    email: 'ali@example.com',
    phone: '09123456789',
    points: 1500,
    tier: 'Gold',
    joinDate: '2024-01-15',
    lastPurchase: '2024-05-01',
  },
  // Add more mock data
]

const mockPurchases: Purchase[] = [
  {
    id: '1',
    customerId: '1',
    amount: 100,
    pointsEarned: 10,
    date: '2024-05-01',
    description: 'خرید قهوه',
  },
]

const mockRules: LoyaltyRule[] = [
  {
    id: '1',
    name: 'Default Rule',
    pointsPerDollar: 0.1,
    active: true,
  },
]

const mockTiers: Tier[] = [
  {
    id: '1',
    name: 'Bronze',
    minPoints: 0,
    benefits: ['10% discount on next purchase'],
  },
  {
    id: '2',
    name: 'Silver',
    minPoints: 500,
    benefits: ['15% discount', 'Free shipping'],
  },
  {
    id: '3',
    name: 'Gold',
    minPoints: 1000,
    benefits: ['20% discount', 'Free shipping', 'Birthday bonus'],
  },
]

// API functions
export const authApi = {
  login: async (email: string, password: string) => {
    // Mock login
    if (email === 'admin@example.com' && password === 'admin') {
      return {
        user: { id: 'admin', name: 'Admin', email, role: 'admin' as const },
        token: 'admin-token',
      }
    }
    const customer = mockCustomers.find(c => c.email === email)
    if (customer && password === 'password') {
      return {
        user: { ...customer, role: 'customer' as const },
        token: 'customer-token',
      }
    }
    throw new Error('Invalid credentials')
  },
}

export const customerApi = {
  getAll: async (): Promise<Customer[]> => {
    return mockCustomers
  },
  getById: async (id: string): Promise<Customer> => {
    const customer = mockCustomers.find(c => c.id === id)
    if (!customer) throw new Error('Customer not found')
    return customer
  },
  create: async (data: Omit<Customer, 'id' | 'points' | 'tier' | 'joinDate'>): Promise<Customer> => {
    const newCustomer: Customer = {
      ...data,
      id: Date.now().toString(),
      points: 0,
      tier: 'Bronze',
      joinDate: new Date().toISOString().split('T')[0],
    }
    mockCustomers.push(newCustomer)
    return newCustomer
  },
  update: async (id: string, data: Partial<Customer>): Promise<Customer> => {
    const index = mockCustomers.findIndex(c => c.id === id)
    if (index === -1) throw new Error('Customer not found')
    mockCustomers[index] = { ...mockCustomers[index], ...data }
    return mockCustomers[index]
  },
}

export const purchaseApi = {
  getAll: async (): Promise<Purchase[]> => {
    return mockPurchases
  },
  create: async (data: Omit<Purchase, 'id'>): Promise<Purchase> => {
    const newPurchase: Purchase = {
      ...data,
      id: Date.now().toString(),
    }
    mockPurchases.push(newPurchase)
    // Update customer points
    const customer = mockCustomers.find(c => c.id === data.customerId)
    if (customer) {
      customer.points += data.pointsEarned
      // Update tier based on points
      const tier = mockTiers.slice().reverse().find(t => customer.points >= t.minPoints)
      if (tier) customer.tier = tier.name
    }
    return newPurchase
  },
}

export const ruleApi = {
  getAll: async (): Promise<LoyaltyRule[]> => {
    return mockRules
  },
  update: async (id: string, data: Partial<LoyaltyRule>): Promise<LoyaltyRule> => {
    const index = mockRules.findIndex(r => r.id === id)
    if (index === -1) throw new Error('Rule not found')
    mockRules[index] = { ...mockRules[index], ...data }
    return mockRules[index]
  },
}

export const tierApi = {
  getAll: async (): Promise<Tier[]> => {
    return mockTiers
  },
}