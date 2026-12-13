
import { useMemo } from 'react'
import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  CalendarDays,
  ShoppingCart,
  Target,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useMonthlyRevenue } from '../../hooks/useAnalytics'
import './RevenueIntelligence.css'

type MonthlyRevenueRow = {
  year_month: string
  revenue: number
  total_orders: number
}

const numberFormat = new Intl.NumberFormat('en-IN', {
  maximumFractionDigits: 0,
})

const revenueFormat = new Intl.NumberFormat('en-IN', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

const compactFormat = new Intl.NumberFormat('en-IN', {
  notation: 'compact',
  maximumFractionDigits: 1,
})

function formatMonth(value: string) {
  const parts = value.split('-')
  if (parts.length !== 2) return value

  const date = new Date(
    Number(parts[0]),
    Number(parts[1]) - 1,
    1,
  )

  return date.toLocaleDateString('en', {
    month: 'short',
    year: '2-digit',
  })
}

function percentChange(current: number, previous: number) {
  if (previous === 0) return current > 0 ? 100 : 0
  return ((current - previous) / Math.abs(previous)) * 100
}

export default function RevenueIntelligence() {
  const {
    data,
    isLoading,
    isError,
    refetch,
    isFetching,
  } = useMonthlyRevenue()

  const rows = useMemo(() => {
    return [...(data?.data ?? [])]
      .map((item: MonthlyRevenueRow) => ({
        ...item,
        revenue: Number(item.revenue) || 0,
        total_orders: Number(item.total_orders) || 0,
      }))
      .sort((a, b) =>
        a.year_month.localeCompare(b.year_month),
      )
  }, [data])

  const totals = useMemo(() => {
    const revenue = rows.reduce(
      (sum, row) => sum + row.revenue,
      0,
    )

    const orders = rows.reduce(
      (sum, row) => sum + row.total_orders,
      0,
    )

    const averageOrderValue =
      orders > 0 ? revenue / orders : 0

    const latest = rows[rows.length - 1]
    const previous = rows[rows.length - 2]

    const growth =
      latest && previous
        ? percentChange(latest.revenue, previous.revenue)
        : 0

    const bestMonth = rows.reduce<MonthlyRevenueRow | null>(
      (best, row) =>
        !best || row.revenue > best.revenue ? row : best,
      null,
    )

    return {
      revenue,
      orders,
      averageOrderValue,
      growth,
      bestMonth,
    }
  }, [rows])

  const chartRows = rows.map((row) => ({
    ...row,
    monthLabel: formatMonth(row.year_month),
  }))

  const metrics = [
    {
      label: 'Total Revenue',
      value: revenueFormat.format(totals.revenue),
      note: 'Across all available months',
      icon: BarChart3,
    },
    {
      label: 'Total Orders',
      value: numberFormat.format(totals.orders),
      note: 'Monthly order totals combined',
      icon: ShoppingCart,
    },
    {
      label: 'Average Order Value',
      value: revenueFormat.format(totals.averageOrderValue),
      note: 'Revenue divided by orders',
      icon: Target,
    },
    {
      label: 'Latest Month Growth',
      value: `${totals.growth > 0 ? '+' : ''}${totals.growth.toFixed(1)}%`,
      note:
        rows.length > 1
          ? 'Compared with previous month'
          : 'More months needed for comparison',
      icon: Activity,
    },
  ]

  if (isLoading) {
    return (
      <div className="chart-placeholder revenue-state">
        Loading revenue intelligence from PostgreSQL...
      </div>
    )
  }

  if (isError) {
    return (
      <div className="chart-placeholder revenue-state">
        <strong>Unable to load revenue data.</strong>
        <span>
          Check that the backend and PostgreSQL database are running.
        </span>
        <button className="date-filter" onClick={() => refetch()}>
          Try again
        </button>
      </div>
    )
  }

  if (rows.length === 0) {
    return (
      <div className="chart-placeholder revenue-state">
        No monthly revenue data is available yet.
      </div>
    )
  }

  return (
    <>
      <section className="dashboard-welcome">
        <div className="welcome-content">
          <div className="welcome-tag">
            <BarChart3 size={13} />
            REVENUE PERFORMANCE
          </div>

          <h2>Understand your revenue engine.</h2>

          <p>
            Track monthly revenue, order volume and average order
            value using your actual transaction data.
          </p>
        </div>

        <div className="welcome-visual">
          <div className="welcome-orbit orbit-one" />
          <div className="welcome-orbit orbit-two" />
          <div className="welcome-orbit orbit-three" />
          <div className="welcome-visual-icon">
            <BarChart3 size={34} />
          </div>
        </div>
      </section>

      <section className="section-heading">
        <div>
          <h2>Revenue overview</h2>
          <p>{rows.length} monthly reporting periods</p>
        </div>

        <button
          className="date-filter"
          onClick={() => refetch()}
          disabled={isFetching}
        >
          <CalendarDays size={15} />
          {isFetching ? 'Refreshing...' : 'Refresh revenue'}
        </button>
      </section>

      <section className="metric-grid">
        {metrics.map((metric) => {
          const Icon = metric.icon
          const isGrowth =
            metric.label === 'Latest Month Growth'

          return (
            <article className="metric-card" key={metric.label}>
              <div className="metric-card-top">
                <span className="metric-label">
                  {metric.label}
                </span>

                <div className="metric-icon">
                  <Icon size={18} />
                </div>
              </div>

              <div className="metric-value">
                {metric.value}
              </div>

              <div className="metric-card-footer">
                <span>{metric.note}</span>

                {isGrowth &&
                  (totals.growth >= 0 ? (
                    <ArrowUpRight size={14} />
                  ) : (
                    <ArrowDownRight size={14} />
                  ))}
              </div>
            </article>
          )
        })}
      </section>

      <section className="analytics-grid">
        <article className="analytics-panel revenue-panel">
          <div className="panel-heading">
            <div>
              <h3>Monthly revenue trend</h3>
              <p>Revenue generated in each reporting month</p>
            </div>

            <span className="chart-period">Monthly</span>
          </div>

          <div className="revenue-chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={chartRows}
                margin={{
                  top: 12,
                  right: 12,
                  left: 0,
                  bottom: 0,
                }}
              >
                <defs>
                  <linearGradient
                    id="revenueIntelligenceGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="0%"
                      stopColor="#6685ff"
                      stopOpacity={0.34}
                    />
                    <stop
                      offset="95%"
                      stopColor="#6685ff"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#263247"
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis
                  dataKey="monthLabel"
                  tick={{ fill: '#8994aa', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  tick={{ fill: '#8994aa', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(value) =>
                    compactFormat.format(Number(value))
                  }
                />

                <Tooltip
                  contentStyle={{
                    background: '#151d2e',
                    border: '1px solid #303c52',
                    borderRadius: 10,
                    color: '#f1f5ff',
                  }}
                  formatter={(value) => [
                    revenueFormat.format(Number(value)),
                    'Revenue',
                  ]}
                  labelStyle={{ color: '#aab5cc' }}
                />

                <Area
                  type="monotone"
                  dataKey="revenue"
                  stroke="#6685ff"
                  strokeWidth={2.5}
                  fill="url(#revenueIntelligenceGradient)"
                  activeDot={{
                    r: 5,
                    fill: '#91a6ff',
                    stroke: '#080b14',
                    strokeWidth: 2,
                  }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="analytics-panel customer-panel">
          <div className="panel-heading">
            <div>
              <h3>Monthly order volume</h3>
              <p>Number of orders by month</p>
            </div>

            <span className="chart-period">Orders</span>
          </div>

          <div className="revenue-chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={chartRows}
                margin={{
                  top: 12,
                  right: 8,
                  left: 0,
                  bottom: 0,
                }}
              >
                <CartesianGrid
                  stroke="#263247"
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis
                  dataKey="monthLabel"
                  tick={{ fill: '#8994aa', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  tick={{ fill: '#8994aa', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(value) =>
                    compactFormat.format(Number(value))
                  }
                />

                <Tooltip
                  contentStyle={{
                    background: '#151d2e',
                    border: '1px solid #303c52',
                    borderRadius: 10,
                    color: '#f1f5ff',
                  }}
                  formatter={(value) => [
                    numberFormat.format(Number(value)),
                    'Orders',
                  ]}
                  labelStyle={{ color: '#aab5cc' }}
                />

                <Bar
                  dataKey="total_orders"
                  name="Orders"
                  fill="#38c6b0"
                  radius={[5, 5, 0, 0]}
                  maxBarSize={34}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <article className="analytics-panel revenue-table-panel">
        <div className="panel-heading">
          <div>
            <h3>Monthly revenue breakdown</h3>
            <p>
              Revenue, orders and average order value by month
            </p>
          </div>

          {totals.bestMonth && (
            <span className="chart-period">
              Best: {formatMonth(totals.bestMonth.year_month)}
            </span>
          )}
        </div>

        <div className="revenue-table-wrap">
          <table className="revenue-table">
            <thead>
              <tr>
                <th>Month</th>
                <th>Revenue</th>
                <th>Orders</th>
                <th>Average order value</th>
              </tr>
            </thead>

            <tbody>
              {[...rows].reverse().map((row) => (
                <tr key={row.year_month}>
                  <td>
                    <strong>
                      {formatMonth(row.year_month)}
                    </strong>
                  </td>

                  <td>
                    {revenueFormat.format(row.revenue)}
                  </td>

                  <td>
                    {numberFormat.format(row.total_orders)}
                  </td>

                  <td>
                    {revenueFormat.format(
                      row.total_orders > 0
                        ? row.revenue / row.total_orders
                        : 0,
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>

      <div className="dashboard-footer">
        <span>
          <Activity size={13} />
          InsightPulse AI Revenue Intelligence
        </span>

        <span>
          Calculated from monthly PostgreSQL analytics
        </span>
      </div>
    </>
  )
}
