
import { useMemo, useState } from 'react'
import { Package, Search, ShoppingCart, BarChart3, Boxes } from 'lucide-react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'
import { useTopProducts } from '../../hooks/useAnalytics'

function formatNumber(value: number) {
  return new Intl.NumberFormat('en-IN', {
    maximumFractionDigits: 0,
  }).format(value)
}

function formatRevenue(value: number) {
  return new Intl.NumberFormat('en-IN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value)
}

export default function ProductPerformance() {
  const [search, setSearch] = useState('')

  const {
    data,
    isLoading,
    isError,
    refetch,
    isFetching,
  } = useTopProducts(10)

  const products = data?.data ?? []

  const filteredProducts = useMemo(
    () =>
      products.filter((product) => {
        const description = product.description ?? ''
        const query = search.toLowerCase()

        return (
          description.toLowerCase().includes(query) ||
          product.stock_code.toLowerCase().includes(query)
        )
      }),
    [products, search],
  )

  const totalRevenue = products.reduce(
    (sum, product) => sum + product.total_revenue,
    0,
  )

  const totalUnits = products.reduce(
    (sum, product) => sum + product.units_sold,
    0,
  )

  const leadingProduct = [...products].sort(
    (a, b) => b.total_revenue - a.total_revenue,
  )[0]

  if (isLoading) {
    return (
      <div className="product-state">
        <Package size={28} />
        <p>Loading product analytics...</p>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="product-state">
        <Package size={28} />
        <p>Unable to load product performance data.</p>
        <button className="date-filter" onClick={() => refetch()}>
          Try again
        </button>
      </div>
    )
  }

  if (products.length === 0) {
    return (
      <div className="product-state">
        <Package size={28} />
        <p>No product performance data is available.</p>
      </div>
    )
  }

  return (
    <>
      <section className="dashboard-welcome">
        <div className="welcome-content">
          <div className="welcome-tag">
            <Package size={13} />
            PRODUCT INTELLIGENCE
          </div>
          <h2>Know what drives your sales.</h2>
          <p>
            Discover your leading products, compare revenue contribution,
            and understand product demand using actual sales data.
          </p>
        </div>

        <div className="welcome-visual">
          <div className="welcome-orbit orbit-one" />
          <div className="welcome-orbit orbit-two" />
          <div className="welcome-orbit orbit-three" />
          <div className="welcome-visual-icon">
            <Package size={34} />
          </div>
        </div>
      </section>

      <section className="section-heading">
        <div>
          <h2>Product performance</h2>
          <p>Top 10 products ranked by revenue</p>
        </div>

        <button
          className="date-filter"
          onClick={() => refetch()}
          disabled={isFetching}
        >
          {isFetching ? 'Refreshing...' : 'Refresh products'}
        </button>
      </section>

      <section className="metric-grid">
        <article className="metric-card">
          <div className="metric-card-top">
            <span className="metric-label">Products analysed</span>
            <div className="metric-icon">
              <Package size={18} />
            </div>
          </div>
          <div className="metric-value">
            {formatNumber(products.length)}
          </div>
          <div className="metric-card-footer">
            <span>Top products returned by API</span>
          </div>
        </article>

        <article className="metric-card">
          <div className="metric-card-top">
            <span className="metric-label">Top 10 revenue</span>
            <div className="metric-icon">
              <BarChart3 size={18} />
            </div>
          </div>
          <div className="metric-value">
            {formatRevenue(totalRevenue)}
          </div>
          <div className="metric-card-footer">
            <span>Combined revenue of listed products</span>
          </div>
        </article>

        <article className="metric-card">
          <div className="metric-card-top">
            <span className="metric-label">Units sold</span>
            <div className="metric-icon">
              <ShoppingCart size={18} />
            </div>
          </div>
          <div className="metric-value">
            {formatNumber(totalUnits)}
          </div>
          <div className="metric-card-footer">
            <span>Combined units of listed products</span>
          </div>
        </article>

        <article className="metric-card">
          <div className="metric-card-top">
            <span className="metric-label">Leading product</span>
            <div className="metric-icon">
              <Boxes size={18} />
            </div>
          </div>
          <div
            className="metric-value"
            style={{ fontSize: 'clamp(17px, 2vw, 25px)' }}
          >
            {leadingProduct?.stock_code ?? '—'}
          </div>
          <div className="metric-card-footer">
            <span>Highest revenue product</span>
          </div>
        </article>
      </section>

      <section className="analytics-grid">
        <article className="analytics-panel revenue-panel">
          <div className="panel-heading">
            <div>
              <h3>Top products by revenue</h3>
              <p>Revenue comparison across leading products</p>
            </div>
            <span className="chart-period">Top 10</span>
          </div>

          <div style={{ width: '100%', height: 360, marginTop: 20 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={products}
                layout="vertical"
                margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
              >
                <CartesianGrid
                  stroke="#263247"
                  strokeDasharray="3 3"
                  horizontal={false}
                />
                <XAxis
                  type="number"
                  tick={{ fill: '#8994aa', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(value) =>
                    new Intl.NumberFormat('en', {
                      notation: 'compact',
                    }).format(Number(value))
                  }
                />
                <YAxis
                  type="category"
                  dataKey="stock_code"
                  width={85}
                  tick={{ fill: '#aab5cc', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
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
                    'Revenue',
                  ]}
                />
                <Bar
                  dataKey="total_revenue"
                  name="Revenue"
                  fill="#6685ff"
                  radius={[0, 5, 5, 0]}
                  barSize={18}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="analytics-panel customer-panel">
          <div className="panel-heading">
            <div>
              <h3>Units sold</h3>
              <p>Product demand comparison</p>
            </div>
            <span className="chart-period">Top 10</span>
          </div>

          <div style={{ width: '100%', height: 360, marginTop: 20 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={products}
                layout="vertical"
                margin={{ top: 5, right: 15, left: 10, bottom: 5 }}
              >
                <CartesianGrid
                  stroke="#263247"
                  strokeDasharray="3 3"
                  horizontal={false}
                />
                <XAxis
                  type="number"
                  tick={{ fill: '#8994aa', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  type="category"
                  dataKey="stock_code"
                  width={85}
                  tick={{ fill: '#aab5cc', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  contentStyle={{
                    background: '#151d2e',
                    border: '1px solid #303c52',
                    borderRadius: 10,
                    color: '#f1f5ff',
                  }}
                  formatter={(value) => [
                    formatNumber(Number(value)),
                    'Units sold',
                  ]}
                />
                <Bar
                  dataKey="units_sold"
                  name="Units sold"
                  fill="#38c6b0"
                  radius={[0, 5, 5, 0]}
                  barSize={18}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <article
        className="analytics-panel"
        style={{ marginTop: 22, padding: 22 }}
      >
        <div className="panel-heading">
          <div>
            <h3>Product catalogue performance</h3>
            <p>Detailed revenue and sales breakdown</p>
          </div>

          <div className="region-search">
            <Search size={15} />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search products..."
            />
          </div>
        </div>

        <div style={{ overflowX: 'auto', marginTop: 20 }}>
          <table className="region-table">
            <thead>
              <tr>
                <th>Rank</th>
                <th>Product code</th>
                <th>Description</th>
                <th>Units sold</th>
                <th>Total revenue</th>
              </tr>
            </thead>

            <tbody>
              {filteredProducts.map((product, index) => (
                <tr key={product.stock_code}>
                  <td>
                    <span className="region-rank">{index + 1}</span>
                  </td>
                  <td>
                    <strong>{product.stock_code}</strong>
                  </td>
                  <td
                    style={{
                      maxWidth: 260,
                      whiteSpace: 'normal',
                    }}
                  >
                    {product.description || 'Description unavailable'}
                  </td>
                  <td>{formatNumber(product.units_sold)}</td>
                  <td>{formatRevenue(product.total_revenue)}</td>
                </tr>
              ))}

              {filteredProducts.length === 0 && (
                <tr>
                  <td colSpan={5}>No matching products found.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </article>

      <div className="dashboard-footer">
        <span>
          <Package size={13} />
          InsightPulse AI Product Analytics
        </span>
        <span>Data sourced from your PostgreSQL database</span>
      </div>
    </>
  )
}
