import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type {
  Customer, Transaction, FrictionEvent, BankerBrief, DashboardStats,
} from '../types'

const BASE_URL = '/api'

async function fetchJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`)
  if (!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`)
  return res.json()
}

// Customers
export const useCustomers = () =>
  useQuery<Customer[]>({
    queryKey: ['customers'],
    queryFn: () => fetchJSON('/customers'),
  })

export const useCustomer = (id: string) =>
  useQuery<Customer>({
    queryKey: ['customer', id],
    queryFn: () => fetchJSON(`/customers/${id}`),
    enabled: !!id,
  })

export const useTransactions = (customerId: string) =>
  useQuery<Transaction[]>({
    queryKey: ['transactions', customerId],
    queryFn: () => fetchJSON(`/customers/${customerId}/transactions`),
    enabled: !!customerId,
  })

// Friction Events
export const useFrictionEvents = (filter?: string) =>
  useQuery<FrictionEvent[]>({
    queryKey: ['frictionEvents', filter],
    queryFn: () => fetchJSON(`/friction-events${filter && filter !== 'all' ? `?status=${filter}` : ''}`),
    refetchInterval: 10000,
  })

export const useFrictionEvent = (id: string) =>
  useQuery<FrictionEvent>({
    queryKey: ['frictionEvent', id],
    queryFn: () => fetchJSON(`/friction-events/${id}`),
    enabled: !!id,
  })

// Briefs
export const useBrief = (frictionEventId: string) =>
  useQuery<BankerBrief>({
    queryKey: ['brief', frictionEventId],
    queryFn: () => fetchJSON(`/briefs/${frictionEventId}`),
    enabled: !!frictionEventId,
    staleTime: 0,
  })

export const useLogAction = (frictionEventId: string) => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: {
      action: string
      option_id?: string
      notes?: string
      banker_name?: string
    }) =>
      fetch(`${BASE_URL}/briefs/${frictionEventId}/actions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ banker_name: 'Sarah Chen', ...payload }),
      }).then(r => r.json()),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['brief', frictionEventId] })
      queryClient.invalidateQueries({ queryKey: ['frictionEvents'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}

// Dashboard
export const useDashboardStats = () =>
  useQuery<DashboardStats>({
    queryKey: ['dashboard'],
    queryFn: () => fetchJSON('/dashboard/stats'),
    refetchInterval: 15000,
  })
