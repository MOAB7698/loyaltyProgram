export interface Customer {
  id: string
  name: string
  email: string
  phone?: string
  points: number
  tier: string
  joinDate: string
  lastPurchase?: string
}

export interface Purchase {
  id: string
  customerId: string
  amount: number
  pointsEarned: number
  date: string
  description?: string
}

export interface LoyaltyRule {
  id: string
  name: string
  pointsPerDollar: number
  minPurchase?: number
  maxPointsPerPurchase?: number
  active: boolean
}

export interface Tier {
  id: string
  name: string
  minPoints: number
  benefits: string[]
}