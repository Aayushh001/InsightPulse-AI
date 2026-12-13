
import { useMemo } from 'react'
import {
  Users,
  UserCheck,
  TrendingUp,
  Wallet,
  Crown,
  Target,
  AlertTriangle,
} from 'lucide-react'
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
} from 'recharts'
import { useCustomerSegments } from '../../hooks/useAnalytics'
import './CustomerIntelligence.css'

const COLORS = [
  '#6685ff',
  '#9b7bff',
  '#38c6b0',
  '#e5a85c',
  '#ed7b9b',
  '#6c9fcb',
  '#8994aa',
]

function formatNumber(value: number) {
  return new Intl.NumberFormat('en-IN', {
    maximumFractionDigits: 0,
  }).format(value)
}

function formatRevenue(value: number) {
  return new Intl.NumberFormat('en-IN', {
    maximumFractionDigits: 2,
    minimumFractionDigits: 2,
  }).format(value)
}

function CustomerIntelligence() {
  const {
    data,
    isLoading,
    isError,
    refetch,
    isFetching,
  } = useCustomerSegments()

  const segments = useMemo(() => {
    return [...(data?.data ?? [])].sort(
      (a, b) => b.customer_count - a.customer_count,
    )
  }, [data])

  const totalCustomers = segments.reduce(
    (sum, segment) => sum + segment.customer_count,
    0,
  )

  const totalSegmentValue = segments.reduce(
    (sum, segment) =>
      sum +
      segment.customer_count * segment.average_monetary_value,
    0,
  )

  const averageCustomerValue =
    totalCustomers > 0
      ? totalSegmentValue / totalCustomers
      : 0

  const largestSegment = segments[0]

  const topValueSegment = [...segments].sort(
    (a, b) =>
      b.average_monetary_value - a.average_monetary_value,
  )[0]

  const chartData = segments.map((segment) => ({
    name: segment.rfm_segment,
    customers: segment.customer_count,
    averageValue: segment.average_monetary_value,
  }))

  return (
    <div className="customer-intelligence">
      <section className="customer-welcome">
        <div className="customer-welcome-content">
          <div className="customer-eyebrow">
            <Users size={14} />
            CUSTOMER ANALYTICS
          </div>

          <h2>Understand your customers.</h2>

          <p>
            Explore customer segments, identify high-value groups
            and understand how customers contribute to your business.
          </p>
        </div>

        <div className="customer-welcome-icon">
          <Users size={38} />
        </div>
      </section>

      <div className="customer-section-heading">
        <div>
          <h2>Customer overview</h2>
          <p>Customer segmentation based on RFM analysis</p>
        </div>

        <button
          className="customer-refresh"
          onClick={() => refetch()}
          disabled={isFetching}
        >
          <TrendingUp size={15} />
          {isFetching ? 'Refreshing...' : 'Refresh data'}
        </button>
      </div>

      {isLoading && (
        <div className="customer-state">
          Loading customer intelligence...
        </div>
      )}

      {isError && (
        <div className="customer-state customer-error">
          <AlertTriangle size={19} />
          <span>Unable to load customer data.</span>
          <button onClick={() => refetch()}>Try again</button>
        </div>
      )}

      {!isLoading && !isError && segments.length === 0 && (
        <div className="customer-state">
          No customer segmentation data is available.
        </div>
      )}

      {!isLoading && !isError && segments.length > 0 && (
        <>
          <section className="customer-metric-grid">
            <article className="customer-metric-card">
              <div className="customer-metric-top">
                <span>Total Customers</span>
                <div className="customer-metric-icon">
                  <Users size={19} />
                </div>
              </div>
              <strong>{formatNumber(totalCustomers)}</strong>
              <small>Customers across all segments</small>
            </article>

            <article className="customer-metric-card">
              <div className="customer-metric-top">
                <span>Customer Segments</span>
                <div className="customer-metric-icon">
                  <Target size={19} />
                </div>
              </div>
              <strong>{formatNumber(segments.length)}</strong>
              <small>Distinct RFM segments</small>
            </article>

            <article className="customer-metric-card">
              <div className="customer-metric-top">
                <span>Average Customer Value</span>
                <div className="customer-metric-icon">
                  <Wallet size={19} />
                </div>
              </div>
              <strong>{formatRevenue(averageCustomerValue)}</strong>
              <small>Weighted average monetary value</small>
            </article>

            <article className="customer-metric-card">
              <div className="customer-metric-top">
                <span>Largest Segment</span>
                <div className="customer-metric-icon">
                  <UserCheck size={19} />
                </div>
              </div>
              <strong className="customer-segment-value">
                {largestSegment?.rfm_segment ?? '—'}
              </strong>
              <small>
                {largestSegment
                  ? `${formatNumber(largestSegment.customer_count)} customers`
                  : 'No segment available'}
              </small>
            </article>
          </section>

          <section className="customer-chart-grid">
            <article className="customer-panel">
              <div className="customer-panel-heading">
                <div>
                  <h3>Customer distribution</h3>
                  <p>Share of customers by RFM segment</p>
                </div>
                <span className="customer-chart-label">Distribution</span>
              </div>

              <div className="customer-chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={chartData}
                      dataKey="customers"
                      nameKey="name"
                      cx="50%"
                      cy="45%"
                      innerRadius={68}
                      outerRadius={105}
                      paddingAngle={3}
                      stroke="none"
                    >
                      {chartData.map((entry, index) => (
                        <Cell
                          key={entry.name}
                          fill={COLORS[index % COLORS.length]}
                        />
                      ))}
                    </Pie>

                    <Tooltip
                      contentStyle={{
                        background: '#151d2e',
                        border: '1px solid #303c52',
                        borderRadius: 10,
                        color: '#f1f5ff',
                      }}
                      formatter={(value) => [
                        formatNumber(Number(value)),
                        'Customers',
                      ]}
                    />

                    <Legend
                      verticalAlign="bottom"
                      iconType="circle"
                      formatter={(value) => (
                        <span className="customer-legend">
                          {value}
                        </span>
                      )}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </article>

            <article className="customer-panel">
              <div className="customer-panel-heading">
                <div>
                  <h3>Average monetary value</h3>
                  <p>Average customer value by segment</p>
                </div>
                <span className="customer-chart-label">RFM value</span>
              </div>

              <div className="customer-chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={chartData}
                    margin={{
                      top: 10,
                      right: 10,
                      left: 5,
                      bottom: 45,
                    }}
                  >
                    <CartesianGrid
                      stroke="#263247"
                      strokeDasharray="3 3"
                      vertical={false}
                    />

                    <XAxis
                      dataKey="name"
                      interval={0}
                      angle={-25}
                      textAnchor="end"
                      tick={{
                        fill: '#aab5cc',
                        fontSize: 10,
                      }}
                      axisLine={false}
                      tickLine={false}
                    />

                    <YAxis
                      tick={{
                        fill: '#8994aa',
                        fontSize: 10,
                      }}
                      axisLine={false}
                      tickLine={false}
                      tickFormatter={(value) =>
                        new Intl.NumberFormat('en', {
                          notation: 'compact',
                        }).format(Number(value))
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
                        formatRevenue(Number(value)),
                        'Average value',
                      ]}
                    />

                    <Bar
                      dataKey="averageValue"
                      name="Average value"
                      fill="#6685ff"
                      radius={[5, 5, 0, 0]}
                      barSize={30}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </article>
          </section>

          <section className="customer-insight-grid">
            <article className="customer-insight-card">
              <div className="customer-insight-icon">
                <Crown size={20} />
              </div>
              <div>
                <span>Highest-value segment</span>
                <h3>{topValueSegment?.rfm_segment ?? '—'}</h3>
                <p>
                  Average monetary value:{' '}
                  {formatRevenue(
                    topValueSegment?.average_monetary_value ?? 0,
                  )}
                </p>
              </div>
            </article>

            <article className="customer-insight-card">
              <div className="customer-insight-icon">
                <Users size={20} />
              </div>
              <div>
                <span>Largest customer group</span>
                <h3>{largestSegment?.rfm_segment ?? '—'}</h3>
                <p>
                  Represents{' '}
                  {totalCustomers > 0
                    ? (
                        (largestSegment.customer_count /
                          totalCustomers) *
                        100
                      ).toFixed(1)
                    : '0.0'}
                  % of your customers.
                </p>
              </div>
            </article>
          </section>

          <article className="customer-panel customer-table-panel">
            <div className="customer-panel-heading">
              <div>
                <h3>Customer segment breakdown</h3>
                <p>Detailed RFM segment performance</p>
              </div>
              <span className="customer-chart-label">
                {segments.length} segments
              </span>
            </div>

            <div className="customer-table-wrap">
              <table className="customer-table">
                <thead>
                  <tr>
                    <th>Customer Segment</th>
                    <th>Customers</th>
                    <th>Customer Share</th>
                    <th>Average Monetary Value</th>
                  </tr>
                </thead>

                <tbody>
                  {segments.map((segment, index) => {
                    const share =
                      totalCustomers > 0
                        ? (segment.customer_count /
                            totalCustomers) *
                          100
                        : 0

                    return (
                      <tr key={segment.rfm_segment}>
                        <td>
                          <div className="customer-segment-name">
                            <span
                              className="customer-segment-dot"
                              style={{
                                background:
                                  COLORS[index % COLORS.length],
                              }}
                            />
                            <strong>{segment.rfm_segment}</strong>
                          </div>
                        </td>

                        <td>{formatNumber(segment.customer_count)}</td>

                        <td>
                          <div className="customer-share-cell">
                            <div className="customer-share-track">
                              <div
                                className="customer-share-fill"
                                style={{ width: `${share}%` }}
                              />
                            </div>
                            <span>{share.toFixed(1)}%</span>
                          </div>
                        </td>

                        <td>
                          {formatRevenue(
                            segment.average_monetary_value,
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </article>

          <div className="customer-footer">
            <span>
              <Users size={14} />
              InsightPulse AI Customer Intelligence
            </span>
            <span>
              Powered by PostgreSQL RFM segmentation data
            </span>
          </div>
        </>
      )}
    </div>
  )
}

export default CustomerIntelligence
