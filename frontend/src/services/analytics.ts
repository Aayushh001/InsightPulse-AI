
import { api } from './api'

import type {
  BusinessOverview,
  MonthlyRevenue,
  RegionalPerformance,
  TopProduct,
  CustomerSegment,
} from '../types/analytics'

export const analyticsService = {
  getOverview: async (): Promise<BusinessOverview> => {
    const { data } = await api.get('/api/v1/analytics/overview')
    return data
  },

  getMonthlyRevenue: async (): Promise<{ data: MonthlyRevenue[] }> => {
    const { data } = await api.get('/api/v1/analytics/monthly-revenue')
    return data
  },

  getRegions: async (): Promise<{ data: RegionalPerformance[] }> => {
    const { data } = await api.get('/api/v1/analytics/regions')
    return data
  },

  getTopProducts: async (
    limit = 10,
  ): Promise<{ data: TopProduct[] }> => {
    const { data } = await api.get('/api/v1/analytics/top-products', {
      params: { limit },
    })
    return data
  },

  getCustomerSegments: async (): Promise<{ data: CustomerSegment[] }> => {
    const { data } = await api.get('/api/v1/analytics/customer-segments')
    return data
  },
}
