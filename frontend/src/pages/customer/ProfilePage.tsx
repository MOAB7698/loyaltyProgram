import { useState } from 'react'
import { useAuthStore } from '../../stores/auth'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/Card'
import { formatDate } from '../../lib/utils'
import {
  PencilSquareIcon as PencilIcon,
  PhoneIcon,
  MapPinIcon,
  CalendarDaysIcon as CalendarIcon,
  UserIcon,
} from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'

const profileSchema = z.object({
  firstName: z.string().min(1, 'First name is required'),
  lastName: z.string().min(1, 'Last name is required'),
  mobile: z.string().min(1, 'Mobile is required'),
  birthDate: z.string().optional(),
  city: z.string().optional(),
})

type ProfileForm = z.infer<typeof profileSchema>

export default function ProfilePage() {
  const [isEditing, setIsEditing] = useState(false)
  const { user } = useAuthStore()

  // Mock customer data - in real app this would come from API
  const customerData = {
    firstName: user?.firstName || '',
    lastName: user?.lastName || '',
    mobile: '+98 912 345 6789',
    birthDate: '1990-05-15',
    city: 'Tehran',
    joinDate: '2023-01-15',
    totalPurchases: 15,
    totalSpent: 2500000,
    loyaltyPoints: 1250,
  }

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    values: {
      firstName: customerData.firstName,
      lastName: customerData.lastName,
      mobile: customerData.mobile,
      birthDate: customerData.birthDate,
      city: customerData.city,
    },
  })

  const onSubmit = async (data: ProfileForm) => {
    try {
      // In real app, call API to update profile
      console.log('Updating profile:', data)
      toast.success('Profile updated successfully')
      setIsEditing(false)
    } catch (error) {
      toast.error('Failed to update profile')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Profile</h1>
          <p className="text-muted-foreground">
            Manage your account information
          </p>
        </div>
        <Button onClick={() => setIsEditing(!isEditing)}>
          <PencilIcon className="h-4 w-4 mr-2" />
          {isEditing ? 'Cancel' : 'Edit Profile'}
        </Button>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        {/* Profile Form */}
        <div className="md:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Personal Information</CardTitle>
              <CardDescription>
                Update your personal details
              </CardDescription>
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
                      <label className="text-sm font-medium">City</label>
                      <Input {...register('city')} />
                    </div>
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
                    <Button type="submit">
                      Save Changes
                    </Button>
                  </div>
                </form>
              ) : (
                <div className="space-y-4">
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="flex items-center space-x-2">
                      <UserIcon className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="font-medium">{customerData.firstName} {customerData.lastName}</p>
                        <p className="text-sm text-muted-foreground">Full Name</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <PhoneIcon className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="font-medium">{customerData.mobile}</p>
                        <p className="text-sm text-muted-foreground">Mobile</p>
                      </div>
                    </div>
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    {customerData.birthDate && (
                      <div className="flex items-center space-x-2">
                        <CalendarIcon className="h-5 w-5 text-muted-foreground" />
                        <div>
                          <p className="font-medium">{formatDate(customerData.birthDate)}</p>
                          <p className="text-sm text-muted-foreground">Birth Date</p>
                        </div>
                      </div>
                    )}
                    {customerData.city && (
                      <div className="flex items-center space-x-2">
                        <MapPinIcon className="h-5 w-5 text-muted-foreground" />
                        <div>
                          <p className="font-medium">{customerData.city}</p>
                          <p className="text-sm text-muted-foreground">City</p>
                        </div>
                      </div>
                    )}
                  </div>

                  <div className="pt-4 border-t">
                    <div className="flex items-center space-x-2">
                      <CalendarIcon className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="font-medium">{formatDate(customerData.joinDate)}</p>
                        <p className="text-sm text-muted-foreground">Member Since</p>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Stats */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Loyalty Summary</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="font-medium">Current Points</span>
                <span className="text-2xl font-bold text-yellow-600">
                  {customerData.loyaltyPoints.toLocaleString()}
                </span>
              </div>

              <div className="flex items-center justify-between">
                <span className="font-medium">Total Purchases</span>
                <span className="text-lg">{customerData.totalPurchases}</span>
              </div>

              <div className="flex items-center justify-between">
                <span className="font-medium">Total Spent</span>
                <span className="text-lg font-semibold">
                  {customerData.totalSpent.toLocaleString()} IRR
                </span>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Account Status</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Email Verified</span>
                  <span className="text-green-600 text-sm">✓</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Mobile Verified</span>
                  <span className="text-green-600 text-sm">✓</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Loyalty Status</span>
                  <span className="text-green-600 text-sm">Active</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}