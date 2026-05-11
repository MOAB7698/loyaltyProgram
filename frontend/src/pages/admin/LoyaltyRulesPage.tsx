import { useState } from 'react'
import { useLoyaltyRules, useCreateLoyaltyRule } from '../../hooks/api'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/Card'
import LoadingSpinner from '../../components/ui/LoadingSpinner'
import { formatDate } from '../../lib/utils'
import {
  PlusIcon,
  Cog6ToothIcon as CogIcon,
  CheckCircleIcon,
  XCircleIcon,
} from '@heroicons/react/24/outline'

const loyaltyRuleSchema = z.object({
  name: z.string().min(1, 'Name is required'),
  ruleType: z.enum(['per_amount', 'fixed', 'event', 'manual', 'count_based', 'vip_multiplier']),
  config: z.record(z.any()),
  priority: z.number().min(0),
  isActive: z.boolean(),
  expirationDate: z.string().optional(),
})

type LoyaltyRuleForm = z.infer<typeof loyaltyRuleSchema>

export default function LoyaltyRulesPage() {
  const [showForm, setShowForm] = useState(false)

  const { data: rules, isLoading } = useLoyaltyRules()
  const createRuleMutation = useCreateLoyaltyRule()

  const {
    register,
    handleSubmit,
    reset,
    watch,
    setValue,
    formState: { errors },
  } = useForm<LoyaltyRuleForm>({
    resolver: zodResolver(loyaltyRuleSchema),
    defaultValues: {
      priority: 0,
      isActive: true,
    },
  })

  const ruleType = watch('ruleType')

  const onSubmit = async (data: LoyaltyRuleForm) => {
    try {
      await createRuleMutation.mutateAsync(data)
      reset()
      setShowForm(false)
    } catch (error) {
      // Error handled by mutation
    }
  }

  const getRuleTypeDescription = (type: string) => {
    const descriptions = {
      per_amount: 'Award points based on purchase amount',
      fixed: 'Award fixed number of points',
      event: 'Special event-based rewards',
      manual: 'Manually assigned points',
      count_based: 'Points based on purchase count',
      vip_multiplier: 'Multiplier for VIP customers',
    }
    return descriptions[type as keyof typeof descriptions] || type
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Loyalty Rules</h1>
          <p className="text-muted-foreground">
            Configure how customers earn loyalty points
          </p>
        </div>
        <Button onClick={() => setShowForm(!showForm)}>
          <PlusIcon className="h-4 w-4 mr-2" />
          {showForm ? 'Cancel' : 'New Rule'}
        </Button>
      </div>

      {/* Add Rule Form */}
      {showForm && (
        <Card>
          <CardHeader>
            <CardTitle>Create Loyalty Rule</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium">Rule Name</label>
                  <Input {...register('name')} placeholder="e.g., Standard Purchase Points" />
                  {errors.name && (
                    <p className="text-sm text-destructive mt-1">{errors.name.message}</p>
                  )}
                </div>
                <div>
                  <label className="text-sm font-medium">Rule Type</label>
                  <select
                    {...register('ruleType')}
                    className="w-full px-3 py-2 border rounded-md"
                  >
                    <option value="">Select rule type</option>
                    <option value="per_amount">Per Amount</option>
                    <option value="fixed">Fixed Points</option>
                    <option value="event">Event Based</option>
                    <option value="manual">Manual</option>
                    <option value="count_based">Count Based</option>
                    <option value="vip_multiplier">VIP Multiplier</option>
                  </select>
                  {errors.ruleType && (
                    <p className="text-sm text-destructive mt-1">{errors.ruleType.message}</p>
                  )}
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium">Priority</label>
                  <Input
                    type="number"
                    {...register('priority', { valueAsNumber: true })}
                  />
                  {errors.priority && (
                    <p className="text-sm text-destructive mt-1">{errors.priority.message}</p>
                  )}
                </div>
                <div>
                  <label className="text-sm font-medium">Expiration Date</label>
                  <Input type="date" {...register('expirationDate')} />
                </div>
              </div>

              {/* Rule-specific configuration */}
              {ruleType === 'per_amount' && (
                <div>
                  <label className="text-sm font-medium">Points per Currency Unit</label>
                  <Input
                    type="number"
                    step="0.01"
                    placeholder="e.g., 1 point per 1000 IRR"
                    onChange={(e) => {
                      const config = { pointsPerUnit: parseFloat(e.target.value) || 0 }
                      setValue('config', config)
                    }}
                  />
                </div>
              )}

              {ruleType === 'fixed' && (
                <div>
                  <label className="text-sm font-medium">Fixed Points</label>
                  <Input
                    type="number"
                    placeholder="e.g., 100 points"
                    onChange={(e) => {
                      const config = { fixedPoints: parseInt(e.target.value) || 0 }
                      setValue('config', config)
                    }}
                  />
                </div>
              )}

              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  {...register('isActive')}
                  className="rounded"
                />
                <label className="text-sm font-medium">Active</label>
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
                <Button type="submit" disabled={createRuleMutation.isPending}>
                  {createRuleMutation.isPending ? 'Creating...' : 'Create Rule'}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Rules List */}
      <Card>
        <CardHeader>
          <CardTitle>Active Rules</CardTitle>
          <CardDescription>
            Current loyalty point earning rules
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <LoadingSpinner size="lg" />
            </div>
          ) : !rules?.data?.length ? (
            <div className="text-center py-12">
              <p className="text-muted-foreground">No loyalty rules configured</p>
            </div>
          ) : (
            <div className="space-y-4">
              {rules.data.map((rule) => (
                <div
                  key={rule.id}
                  className="flex items-center justify-between p-4 border rounded-lg hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 bg-primary/10 rounded-full flex items-center justify-center">
                      <CogIcon className="h-6 w-6 text-primary" />
                    </div>
                    <div>
                      <h3 className="font-semibold">{rule.name}</h3>
                      <p className="text-sm text-muted-foreground">
                        {getRuleTypeDescription(rule.ruleType)}
                      </p>
                      <div className="flex items-center space-x-4 text-xs text-muted-foreground mt-1">
                        <span>Priority: {rule.priority}</span>
                        {rule.expirationDate && (
                          <span>Expires: {formatDate(rule.expirationDate)}</span>
                        )}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {rule.isActive ? (
                      <CheckCircleIcon className="h-5 w-5 text-green-500" />
                    ) : (
                      <XCircleIcon className="h-5 w-5 text-red-500" />
                    )}
                    <Button variant="outline" size="sm">
                      Edit
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}