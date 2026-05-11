import { useAuthStore } from '../../stores/auth'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/Card'
import { formatCurrency, formatNumber } from '../../lib/utils'
import {
  StarIcon,
  ShoppingBagIcon,
  TrophyIcon,
  GiftIcon,
} from '@heroicons/react/24/outline'

export default function CustomerDashboard() {
  const { user } = useAuthStore()

  // Mock data - in real app this would come from API
  const customerStats = {
    points: 1250,
    totalPurchases: 15,
    totalSpent: 2500000, // in IRR
    currentTier: 'Gold',
    nextTier: 'Platinum',
    pointsToNextTier: 750,
  }

  const recentPurchases = [
    { id: 1, amount: 150000, date: '2024-01-15', points: 150 },
    { id: 2, amount: 250000, date: '2024-01-10', points: 250 },
    { id: 3, amount: 75000, date: '2024-01-05', points: 75 },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Welcome back, {user?.firstName}!</h1>
        <p className="text-muted-foreground">
          Here's your loyalty program overview
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Loyalty Points
            </CardTitle>
            <StarIcon className="h-4 w-4 text-yellow-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-yellow-600">
              {formatNumber(customerStats.points)}
            </div>
            <p className="text-xs text-muted-foreground">
              Current balance
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Total Purchases
            </CardTitle>
            <ShoppingBagIcon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{customerStats.totalPurchases}</div>
            <p className="text-xs text-muted-foreground">
              Lifetime purchases
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Total Spent
            </CardTitle>
            <GiftIcon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {formatCurrency(customerStats.totalSpent)}
            </div>
            <p className="text-xs text-muted-foreground">
              Total amount spent
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Current Tier
            </CardTitle>
            <TrophyIcon className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              {customerStats.currentTier}
            </div>
            <p className="text-xs text-muted-foreground">
              {customerStats.pointsToNextTier} points to {customerStats.nextTier}
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Recent Purchases */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Purchases</CardTitle>
            <CardDescription>
              Your latest transactions
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentPurchases.map((purchase) => (
                <div key={purchase.id} className="flex items-center justify-between">
                  <div>
                    <p className="font-medium">{formatCurrency(purchase.amount)}</p>
                    <p className="text-sm text-muted-foreground">{purchase.date}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-medium text-green-600">+{purchase.points} points</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Tier Progress */}
        <Card>
          <CardHeader>
            <CardTitle>Tier Progress</CardTitle>
            <CardDescription>
              Your journey to the next tier
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span>{customerStats.currentTier}</span>
                  <span>{customerStats.nextTier}</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div
                    className="bg-primary h-2 rounded-full"
                    style={{ width: '62%' }} // Mock progress
                  ></div>
                </div>
                <p className="text-xs text-muted-foreground mt-2">
                  {customerStats.pointsToNextTier} points needed for {customerStats.nextTier}
                </p>
              </div>

              <div className="pt-4 border-t">
                <h4 className="font-medium mb-2">Tier Benefits</h4>
                <ul className="text-sm text-muted-foreground space-y-1">
                  <li>• 10% discount on all purchases</li>
                  <li>• Priority customer support</li>
                  <li>• Exclusive birthday rewards</li>
                  <li>• Free shipping on orders over 500,000 IRR</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>
            Common tasks you can perform
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-3">
            <button className="p-4 border rounded-lg hover:bg-accent transition-colors text-left">
              <h3 className="font-medium">View Profile</h3>
              <p className="text-sm text-muted-foreground">Update your information</p>
            </button>
            <button className="p-4 border rounded-lg hover:bg-accent transition-colors text-left">
              <h3 className="font-medium">Purchase History</h3>
              <p className="text-sm text-muted-foreground">View all your purchases</p>
            </button>
            <button className="p-4 border rounded-lg hover:bg-accent transition-colors text-left">
              <h3 className="font-medium">Redeem Points</h3>
              <p className="text-sm text-muted-foreground">Use your points for rewards</p>
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}