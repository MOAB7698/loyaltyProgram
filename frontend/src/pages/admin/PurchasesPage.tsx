import { useState } from 'react'
import { usePurchases, useCreatePurchase } from '../../hooks/api'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/Card'
import LoadingSpinner from '../../components/ui/LoadingSpinner'
import { formatCurrency, formatDate } from '../../lib/utils'
import {
  PlusIcon,
  MagnifyingGlassIcon,
  ShoppingBagIcon,
  UserIcon,
} from '@heroicons/react/24/outline'

const purchaseSchema = z.object({
  customerId: z.number().min(1, 'Customer is required'),
  amount: z.number().min(0.01, 'Amount must be greater than 0'),
  purchaseDate: z.string().min(1, 'Purchase date is required'),
  description: z.string().optional(),
  invoiceNumber: z.string().optional(),
  staffName: z.string().optional(),
  branch: z.string().optional(),
})

type PurchaseForm = z.infer<typeof purchaseSchema>

export default function PurchasesPage() {
  const [showForm, setShowForm] = useState(false)
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)

  const { data: purchasesResponse, isLoading } = usePurchases({
    search,
    page,
    limit: 20,
  })
  const createPurchaseMutation = useCreatePurchase()

  const purchases = purchasesResponse?.data || []
  const pagination = purchasesResponse?.pagination

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<PurchaseForm>({
    resolver: zodResolver(purchaseSchema),
  })

  const onSubmit = async (data: PurchaseForm) => {
    try {
      await createPurchaseMutation.mutateAsync(data)
      reset()
      setShowForm(false)
    } catch (error) {
      // Error handled by mutation
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Purchases</h1>
          <p className="text-muted-foreground">
            Record and manage customer purchases
          </p>
        </div>
        <Button onClick={() => setShowForm(!showForm)}>
          <PlusIcon className="h-4 w-4 mr-2" />
          {showForm ? 'Cancel' : 'New Purchase'}
        </Button>
      </div>

      {/* Add Purchase Form */}
      {showForm && (
        <Card>
          <CardHeader>
            <CardTitle>Record New Purchase</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium">Customer ID</label>
                  <Input
                    type="number"
                    {...register('customerId', { valueAsNumber: true })}
                  />
                  {errors.customerId && (
                    <p className="text-sm text-destructive mt-1">{errors.customerId.message}</p>
                  )}
                </div>
                <div>
                  <label className="text-sm font-medium">Amount</label>
                  <Input
                    type="number"
                    step="0.01"
                    {...register('amount', { valueAsNumber: true })}
                  />
                  {errors.amount && (
                    <p className="text-sm text-destructive mt-1">{errors.amount.message}</p>
                  )}
                </div>
              </div>

              <div>
                <label className="text-sm font-medium">Purchase Date</label>
                <Input type="datetime-local" {...register('purchaseDate')} />
                {errors.purchaseDate && (
                  <p className="text-sm text-destructive mt-1">{errors.purchaseDate.message}</p>
                )}
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium">Invoice Number</label>
                  <Input {...register('invoiceNumber')} />
                </div>
                <div>
                  <label className="text-sm font-medium">Staff Name</label>
                  <Input {...register('staffName')} />
                </div>
              </div>

              <div>
                <label className="text-sm font-medium">Branch</label>
                <Input {...register('branch')} />
              </div>

              <div>
                <label className="text-sm font-medium">Description</label>
                <textarea
                  {...register('description')}
                  className="w-full px-3 py-2 border rounded-md"
                  rows={3}
                  placeholder="Optional description of the purchase"
                />
              </div>

              <div className="flex justify-end space-x-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setShowForm(false)
                    reset()
                  }}
                >
                  Cancel
                </Button>
                <Button type="submit" disabled={createPurchaseMutation.isPending}>
                  {createPurchaseMutation.isPending ? 'Recording...' : 'Record Purchase'}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center space-x-2">
            <div className="relative flex-1">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Search purchases..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Purchases List */}
      <Card>
        <CardHeader>
          <CardTitle>Purchase Records</CardTitle>
          <CardDescription>
            {pagination?.total || 0} purchases total
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <LoadingSpinner size="lg" />
            </div>
          ) : purchases.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-muted-foreground">No purchases found</p>
            </div>
          ) : (
            <div className="space-y-4">
              {purchases.map((purchase) => (
                <div
                  key={purchase.id}
                  className="flex items-center justify-between p-4 border rounded-lg hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 bg-primary/10 rounded-full flex items-center justify-center">
                      <ShoppingBagIcon className="h-6 w-6 text-primary" />
                    </div>
                    <div>
                      <h3 className="font-semibold">
                        {formatCurrency(purchase.amount)}
                      </h3>
                      <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                        <span>{formatDate(purchase.purchaseDate)}</span>
                        {purchase.staffName && (
                          <div className="flex items-center space-x-1">
                            <UserIcon className="h-4 w-4" />
                            <span>{purchase.staffName}</span>
                          </div>
                        )}
                        {purchase.branch && (
                          <span>Branch: {purchase.branch}</span>
                        )}
                      </div>
                      {purchase.description && (
                        <p className="text-sm text-muted-foreground mt-1">
                          {purchase.description}
                        </p>
                      )}
                      {purchase.invoiceNumber && (
                        <p className="text-xs text-muted-foreground">
                          Invoice: {purchase.invoiceNumber}
                        </p>
                      )}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-muted-foreground">
                      Customer #{purchase.customerId}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Pagination */}
          {pagination && pagination.pages > 1 && (
            <div className="flex items-center justify-between mt-6">
              <div className="text-sm text-muted-foreground">
                Showing {((pagination.page - 1) * pagination.limit) + 1} to{' '}
                {Math.min(pagination.page * pagination.limit, pagination.total)} of{' '}
                {pagination.total} purchases
              </div>
              <div className="flex items-center space-x-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setPage(page - 1)}
                  disabled={page === 1}
                >
                  Previous
                </Button>
                <span className="text-sm">
                  Page {pagination.page} of {pagination.pages}
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setPage(page + 1)}
                  disabled={page === pagination.pages}
                >
                  Next
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}