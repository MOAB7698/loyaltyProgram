import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useCustomer, useUpdateCustomer, useDeleteCustomer } from '../../hooks/api'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/Card'
import LoadingSpinner from '../../components/ui/LoadingSpinner'
import { formatCurrency, formatDate, formatNumber } from '../../lib/utils'
import {
  ArrowLeftIcon,
  PencilSquareIcon as PencilIcon,
  TrashIcon,
  PhoneIcon,
  MapPinIcon,
  CalendarDaysIcon as CalendarIcon,
  StarIcon,
} from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'

const customerSchema = z.object({
  firstName: z.string().min(1, 'First name is required'),
  lastName: z.string().min(1, 'Last name is required'),
  mobile: z.string().min(1, 'Mobile is required'),
  customerTypeId: z.number().optional(),
  birthDate: z.string().optional(),
  gender: z.enum(['male', 'female', 'other']).optional(),
  city: z.string().optional(),
  description: z.string().optional(),
})

type CustomerForm = z.infer<typeof customerSchema>

export default function CustomerDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [isEditing, setIsEditing] = useState(false)

  const { data: response, isLoading } = useCustomer(Number(id))
  const updateCustomerMutation = useUpdateCustomer()
  const deleteCustomerMutation = useDeleteCustomer()

  const customer = response?.data

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<CustomerForm>({
    resolver: zodResolver(customerSchema),
    values: customer ? {
      firstName: customer.firstName,
      lastName: customer.lastName,
      mobile: customer.mobile,
      customerTypeId: customer.customerTypeId,
      birthDate: customer.birthDate,
      gender: customer.gender,
      city: customer.city,
      description: customer.description,
    } : undefined,
  })

  const onSubmit = async (data: CustomerForm) => {
    try {
      await updateCustomerMutation.mutateAsync({
        id: Number(id),
        data,
      })
      setIsEditing(false)
    } catch (error) {
      // Error handled by mutation
    }
  }

  const handleDelete = async () => {
    if (window.confirm(`Are you sure you want to delete ${customer?.firstName} ${customer?.lastName}?`)) {
      try {
        await deleteCustomerMutation.mutateAsync(Number(id))
        navigate('/admin/customers')
      } catch (error) {
        // Error handled by mutation
      }
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  if (!customer) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">Customer not found</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <Button variant="outline" size="sm" onClick={() => navigate('/admin/customers')}>
            <ArrowLeftIcon className="h-4 w-4 mr-2" />
            Back
          </Button>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">
              {customer.firstName} {customer.lastName}
            </h1>
            <p className="text-muted-foreground">Customer Details</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            onClick={() => setIsEditing(!isEditing)}
          >
            <PencilIcon className="h-4 w-4 mr-2" />
            {isEditing ? 'Cancel' : 'Edit'}
          </Button>
          <Button
            variant="outline"
            onClick={handleDelete}
            disabled={deleteCustomerMutation.isPending}
            className="text-destructive hover:text-destructive"
          >
            <TrashIcon className="h-4 w-4 mr-2" />
            Delete
          </Button>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        {/* Customer Info */}
        <div className="md:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Customer Information</CardTitle>
            </CardHeader>
            <CardContent>
              {isEditing ? (
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                  <div className="grid gap-4 md:grid-cols-2">
                    <div>
                      <label className="text-sm font-medium">First Name</label>
                      <Input {...register('firstName')} />
                      {errors.firstName && (
                        <p className="text-sm text-destructive mt-1">{errors.firstName.message}</p>
                      )}
                    </div>
                    <div>
                      <label className="text-sm font-medium">Last Name</label>
                      <Input {...register('lastName')} />
                      {errors.lastName && (
                        <p className="text-sm text-destructive mt-1">{errors.lastName.message}</p>
                      )}
                    </div>
                  </div>

                  <div>
                    <label className="text-sm font-medium">Mobile</label>
                    <Input {...register('mobile')} />
                    {errors.mobile && (
                      <p className="text-sm text-destructive mt-1">{errors.mobile.message}</p>
                    )}
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    <div>
                      <label className="text-sm font-medium">Birth Date</label>
                      <Input type="date" {...register('birthDate')} />
                    </div>
                    <div>
                      <label className="text-sm font-medium">Gender</label>
                      <select {...register('gender')} className="w-full px-3 py-2 border rounded-md">
                        <option value="">Select gender</option>
                        <option value="male">Male</option>
                        <option value="female">Female</option>
                        <option value="other">Other</option>
                      </select>
                    </div>
                  </div>

                  <div>
                    <label className="text-sm font-medium">City</label>
                    <Input {...register('city')} />
                  </div>

                  <div>
                    <label className="text-sm font-medium">Description</label>
                    <textarea
                      {...register('description')}
                      className="w-full px-3 py-2 border rounded-md"
                      rows={3}
                    />
                  </div>

                  <div className="flex justify-end space-x-2">
                    <Button
                      type="button"
                      variant="outline"
                      onClick={() => {
                        setIsEditing(false)
                        reset()
                      }}
                    >
                      Cancel
                    </Button>
                    <Button type="submit" disabled={updateCustomerMutation.isPending}>
                      {updateCustomerMutation.isPending ? 'Saving...' : 'Save Changes'}
                    </Button>
                  </div>
                </form>
              ) : (
                <div className="space-y-4">
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="flex items-center space-x-2">
                      <PhoneIcon className="h-5 w-5 text-muted-foreground" />
                      <span>{customer.mobile}</span>
                    </div>
                    {customer.city && (
                      <div className="flex items-center space-x-2">
                        <MapPinIcon className="h-5 w-5 text-muted-foreground" />
                        <span>{customer.city}</span>
                      </div>
                    )}
                  </div>

                  {customer.birthDate && (
                    <div className="flex items-center space-x-2">
                      <CalendarIcon className="h-5 w-5 text-muted-foreground" />
                      <span>Born {formatDate(customer.birthDate)}</span>
                    </div>
                  )}

                  {customer.description && (
                    <div>
                      <h4 className="font-medium mb-2">Description</h4>
                      <p className="text-muted-foreground">{customer.description}</p>
                    </div>
                  )}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Stats */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Loyalty Stats</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <StarIcon className="h-5 w-5 text-yellow-500" />
                  <span className="font-medium">Points</span>
                </div>
                <span className="text-2xl font-bold text-yellow-600">
                  {formatNumber(customer.loyaltyPoints)}
                </span>
              </div>

              <div className="flex items-center justify-between">
                <span className="font-medium">Purchases</span>
                <span className="text-lg">{formatNumber(customer.purchaseCount)}</span>
              </div>

              <div className="flex items-center justify-between">
                <span className="font-medium">Total Spent</span>
                <span className="text-lg font-semibold">
                  {formatCurrency(customer.totalSpending)}
                </span>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Timeline</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm text-muted-foreground">
                <div>Created: {formatDate(customer.createdAt)}</div>
                <div>Last Updated: {formatDate(customer.updatedAt)}</div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Purchase History */}
      <Card>
        <CardHeader>
          <CardTitle>Purchase History</CardTitle>
          <CardDescription>Recent purchases by this customer</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-muted-foreground">
            Purchase history will be displayed here
          </div>
        </CardContent>
      </Card>
    </div>
  )
}