
import { useQuery } from '@tanstack/react-query'
import { analyticsService } from '../services/analytics'

export const useOverview = () =>
  useQuery({
    queryKey: ['analytics', 'overview'],
    queryFn: analyticsService.getOverview,
    staleTime: 60_000,
    retry: 2,
  })

export const useMonthlyRevenue = () =>
  useQuery({
    queryKey: ['analytics', 'monthly-revenue'],
    queryFn: analyticsService.getMonthlyRevenue,
    staleTime: 60_000,
  })

export const useRegions = () =>
  useQuery({
    queryKey: ['analytics', 'regions'],
    queryFn: analyticsService.getRegions,
    staleTime: 60_000,
  })

export const useTopProducts = (limit = 10) =>
  useQuery({
    queryKey: ['analytics', 'top-products', limit],
    queryFn: () => analyticsService.getTopProducts(limit),
    staleTime: 60_000,
  })

export const useCustomerSegments = () =>
  useQuery({
    queryKey: ['analytics', 'customer-segments'],
    queryFn: analyticsService.getCustomerSegments,
    staleTime: 60_000,
  })
