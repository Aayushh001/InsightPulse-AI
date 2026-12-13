
export interface BusinessOverview {
  total_revenue: number
  total_orders: number
  total_customers: number
  total_products: number
  units_sold: number
}

export interface MonthlyRevenue {
  year_month: string
  revenue: number
  total_orders: number
}

export interface RegionalPerformance {
  country: string
  total_revenue: number
  total_orders: number
  total_customers: number
}

export interface TopProduct {
  stock_code: string
  description: string | null
  units_sold: number
  total_revenue: number
}

export interface CustomerSegment {
  rfm_segment: string
  customer_count: number
  average_monetary_value: number
}
