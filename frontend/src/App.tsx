
import './App.css'
import { useMemo, useState } from 'react'
import ProductPerformance from './components/dashboard/ProductPerformance'
import RevenueIntelligence from './components/dashboard/RevenueIntelligence'
import {
  Activity,
  ArrowUpRight,
  BarChart3,
  Bell,
  CalendarDays,
  ChevronDown,
  Command,
  FileText,
  Globe2,
  LayoutDashboard,
  Menu,
  Package,
  PanelLeftClose,
  RefreshCw,
  Search,
  Settings,
  ShoppingCart,
  Sparkles,
  Users,
  X,
} from 'lucide-react'

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  Legend,
  BarChart,
  Bar,
} from 'recharts'

import {
  useOverview,
  useMonthlyRevenue,
  useCustomerSegments,
  useRegions,
} from './hooks/useAnalytics'

const navigation = [
  {
    label: 'WORKSPACE',
    items: [
      { name: 'Overview', icon: LayoutDashboard },
      { name: 'Revenue Intelligence', icon: BarChart3 },
      { name: 'Customer Intelligence', icon: Users },
      { name: 'Product Performance', icon: Package },
      { name: 'Regional Analytics', icon: Globe2 },
    ],
  },
  {
    label: 'INTELLIGENCE',
    items: [
      { name: 'AI Copilot', icon: Sparkles },
      { name: 'Reports', icon: FileText },
    ],
  },
]

const segmentColors = [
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
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value)
}

function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [searchOpen, setSearchOpen] = useState(false)
  const [regionSearch, setRegionSearch] = useState('')

  const {
    data: overview,
    isLoading,
    isError,
    refetch,
    isFetching,
  } = useOverview()

  const {
    data: monthlyRevenue,
    isLoading: revenueLoading,
    isError: revenueError,
  } = useMonthlyRevenue()

  const {
    data: customerSegments,
    isLoading: segmentsLoading,
    isError: segmentsError,
  } = useCustomerSegments()

  const {
    data: regions,
    isLoading: regionsLoading,
    isError: regionsError,
    refetch: refetchRegions,
    isFetching: regionsFetching,
  } = useRegions()

  const pageDescription: Record<string, string> = {
    Overview: 'Your business performance at a glance.',
    'Revenue Intelligence': 'Understand revenue trends and sales performance.',
    'Customer Intelligence': 'Explore customer behaviour and segmentation.',
    'Product Performance': 'Discover your best-performing products.',
    'Regional Analytics': 'Compare business performance across regions.',
    'AI Copilot': 'Ask questions and get insights from your business data.',
    Reports: 'Your business intelligence reports and analysis.',
  }

  const metrics = [
    {
      label: 'Total Revenue',
      value: overview ? formatRevenue(overview.total_revenue) : null,
      icon: BarChart3,
      description: 'Revenue generated',
    },
    {
      label: 'Total Orders',
      value: overview ? formatNumber(overview.total_orders) : null,
      icon: ShoppingCart,
      description: 'Unique transactions',
    },
    {
      label: 'Total Customers',
      value: overview ? formatNumber(overview.total_customers) : null,
      icon: Users,
      description: 'Unique customers',
    },
    {
      label: 'Total Products',
      value: overview ? formatNumber(overview.total_products) : null,
      icon: Package,
      description: 'Unique products',
    },
    {
      label: 'Units Sold',
      value: overview ? formatNumber(overview.units_sold) : null,
      icon: Activity,
      description: 'Total quantity sold',
    },
  ]

  const revenueData = monthlyRevenue?.data ?? []
  const segmentData = customerSegments?.data ?? []
  const regionData = regions?.data ?? []

  const sortedRegions = useMemo(
    () =>
      [...regionData].sort(
        (a, b) => b.total_revenue - a.total_revenue,
      ),
    [regionData],
  )

  const filteredRegions = useMemo(
    () =>
      sortedRegions.filter((region) =>
        region.country.toLowerCase().includes(regionSearch.toLowerCase()),
      ),
    [sortedRegions, regionSearch],
  )

  const totalRegionalRevenue = regionData.reduce(
    (sum, region) => sum + region.total_revenue,
    0,
  )

  const totalRegionalOrders = regionData.reduce(
    (sum, region) => sum + region.total_orders,
    0,
  )

  const topRegion = sortedRegions[0]

  const refreshAll = () => {
    refetch()
    refetchRegions()
  }

  return (
    <div className="app-shell">
      {mobileOpen && (
        <button
          className="mobile-overlay"
          onClick={() => setMobileOpen(false)}
          aria-label="Close navigation"
        />
      )}

      <aside
        className={`sidebar ${collapsed ? 'sidebar-collapsed' : ''} ${
          mobileOpen ? 'sidebar-mobile-open' : ''
        }`}
      >
        <div className="sidebar-brand">
          <div className="brand-mark">
            <Activity size={21} />
          </div>

          {!collapsed && (
            <div className="brand-copy">
              <span className="brand-name">InsightPulse</span>
              <span className="brand-ai">AI</span>
              <span className="brand-caption">INTELLIGENCE PLATFORM</span>
            </div>
          )}

          <button
            className="sidebar-collapse"
            onClick={() => setCollapsed(!collapsed)}
            aria-label="Toggle sidebar"
          >
            <PanelLeftClose size={17} />
          </button>

          <button
            className="mobile-close"
            onClick={() => setMobileOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        {!collapsed && (
          <button className="workspace-switcher">
            <div className="workspace-icon">
              <Command size={16} />
            </div>
            <div className="workspace-copy">
              <span>Workspace</span>
              <strong>My Business</strong>
            </div>
            <ChevronDown size={15} />
          </button>
        )}

        <nav className="sidebar-navigation">
          {navigation.map((group) => (
            <div className="nav-group" key={group.label}>
              {!collapsed && (
                <div className="nav-group-label">{group.label}</div>
              )}

              {group.items.map((item) => {
                const Icon = item.icon
                const active = activePage === item.name

                return (
                  <button
                    key={item.name}
                    className={`nav-item ${active ? 'nav-item-active' : ''}`}
                    onClick={() => {
                      setActivePage(item.name)
                      setMobileOpen(false)
                    }}
                    title={collapsed ? item.name : undefined}
                  >
                    <Icon size={18} />
                    {!collapsed && <span>{item.name}</span>}
                    {active && <span className="nav-active-indicator" />}
                  </button>
                )
              })}
            </div>
          ))}
        </nav>

        {!collapsed && (
          <div className="sidebar-bottom">
            <div className="upgrade-card">
              <div className="upgrade-icon">
                <Sparkles size={17} />
              </div>
              <strong>Unlock more insights</strong>
              <p>Discover deeper insights with AI-powered analytics.</p>
              <button onClick={() => setActivePage('AI Copilot')}>
                Explore AI <ArrowUpRight size={14} />
              </button>
            </div>

            <button
              className="nav-item settings-link"
              onClick={() => setActivePage('Settings')}
            >
              <Settings size={18} />
              <span>Settings</span>
            </button>

            <div className="sidebar-profile">
              <div className="profile-avatar">AK</div>
              <div className="profile-copy">
                <strong>Ayush Kumar</strong>
                <span>Administrator</span>
              </div>
              <ChevronDown size={15} />
            </div>
          </div>
        )}
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={20} />
            </button>

            <div className="breadcrumb">
              <span>Workspace</span>
              <span className="breadcrumb-divider">/</span>
              <strong>{activePage}</strong>
            </div>
          </div>

          <div className="topbar-actions">
            <button
              className="icon-button"
              onClick={() => setSearchOpen(!searchOpen)}
              aria-label="Search"
            >
              <Search size={18} />
            </button>

            <button className="icon-button" aria-label="Notifications">
              <Bell size={18} />
              <span className="notification-dot" />
            </button>

            <div className="topbar-divider" />

            <div className="topbar-user">
              <div className="profile-avatar">AK</div>
              <ChevronDown size={14} />
            </div>
          </div>

          {searchOpen && (
            <div className="search-panel">
              <Search size={17} />
              <input
                autoFocus
                placeholder="Search analytics, reports..."
                onKeyDown={(event) => {
                  if (event.key === 'Escape') setSearchOpen(false)
                }}
              />
              <button
                onClick={() => setSearchOpen(false)}
                aria-label="Close search"
              >
                <X size={17} />
              </button>
            </div>
          )}
        </header>

        <div className="dashboard-content">
          <section className="page-heading">
            <div>
              <div className="eyebrow">BUSINESS INTELLIGENCE</div>
              <h1>{activePage}</h1>
              <p>
                {pageDescription[activePage] ??
                  'Manage your workspace preferences.'}
              </p>
            </div>

            <div className="page-heading-actions">
              <button className="date-filter">
                <CalendarDays size={15} />
                All time
                <ChevronDown size={14} />
              </button>

              <button
                className="date-filter"
                onClick={refreshAll}
                disabled={isFetching || regionsFetching}
              >
                <RefreshCw
                  size={15}
                  className={
                    isFetching || regionsFetching ? 'animate-spin' : ''
                  }
                />
                Refresh data
              </button>
            </div>
          </section>

          {activePage === 'Overview' ? (
            <>
              <section className="dashboard-welcome">
                <div className="welcome-content">
                  <div className="welcome-tag">
                    <Sparkles size={13} />
                    YOUR BUSINESS AT A GLANCE
                  </div>
                  <h2>Good to see you, Ayush.</h2>
                  <p>
                    Here's what's happening across your business. Your
                    dashboard is connected to your live analytics database.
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
                  <h2>Performance overview</h2>
                  <p>Your key business metrics</p>
                </div>

                <div
                  className={`connection-status ${
                    isError ? 'connection-error' : ''
                  }`}
                >
                  <span className="connection-dot" />
                  {isLoading
                    ? 'Connecting...'
                    : isError
                      ? 'Connection error'
                      : 'Live PostgreSQL data'}
                </div>
              </section>

              {isError && (
                <div className="error-banner">
                  Unable to load analytics data. Check that your backend and
                  database are running.
                  <button onClick={() => refetch()}>Try again</button>
                </div>
              )}

              <section className="metric-grid">
                {metrics.map((metric) => {
                  const Icon = metric.icon

                  return (
                    <article className="metric-card" key={metric.label}>
                      <div className="metric-card-top">
                        <span className="metric-label">{metric.label}</span>
                        <div className="metric-icon">
                          <Icon size={18} />
                        </div>
                      </div>

                      <div className="metric-value">
                        {isLoading ? (
                          <span className="metric-loading">Loading...</span>
                        ) : isError ? (
                          '—'
                        ) : (
                          metric.value
                        )}
                      </div>

                      <div className="metric-card-footer">
                        <span>{metric.description}</span>
                        <span className="metric-footer-icon">
                          <ArrowUpRight size={14} />
                        </span>
                      </div>
                    </article>
                  )
                })}
              </section>

              <section className="analytics-grid">
                <article className="analytics-panel revenue-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Revenue performance</h3>
                      <p>Monthly revenue trends</p>
                    </div>
                    <span className="chart-period">Monthly</span>
                  </div>

                  {revenueLoading ? (
                    <div className="chart-placeholder">
                      Loading revenue data...
                    </div>
                  ) : revenueError ? (
                    <div className="chart-placeholder">
                      Unable to load revenue data.
                    </div>
                  ) : revenueData.length === 0 ? (
                    <div className="chart-placeholder">
                      No monthly revenue data available.
                    </div>
                  ) : (
                    <div style={{ width: '100%', height: 280, marginTop: 20 }}>
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart
                          data={revenueData}
                          margin={{
                            top: 10,
                            right: 10,
                            left: 0,
                            bottom: 0,
                          }}
                        >
                          <defs>
                            <linearGradient
                              id="revenueGradient"
                              x1="0"
                              y1="0"
                              x2="0"
                              y2="1"
                            >
                              <stop
                                offset="0%"
                                stopColor="#6685ff"
                                stopOpacity={0.35}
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
                            dataKey="year_month"
                            tick={{ fill: '#8994aa', fontSize: 11 }}
                            axisLine={false}
                            tickLine={false}
                            tickFormatter={(value) => String(value).slice(2)}
                          />

                          <YAxis
                            tick={{ fill: '#8994aa', fontSize: 11 }}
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
                              'Revenue',
                            ]}
                            labelStyle={{ color: '#aab5cc' }}
                          />

                          <Area
                            type="monotone"
                            dataKey="revenue"
                            stroke="#6685ff"
                            strokeWidth={2.5}
                            fill="url(#revenueGradient)"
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
                  )}
                </article>

                <article className="analytics-panel customer-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Customer intelligence</h3>
                      <p>Customer segmentation overview</p>
                    </div>
                    <span className="chart-period">RFM segments</span>
                  </div>

                  {segmentsLoading ? (
                    <div className="chart-placeholder">
                      Loading customer segments...
                    </div>
                  ) : segmentsError ? (
                    <div className="chart-placeholder">
                      Unable to load customer segments.
                    </div>
                  ) : segmentData.length === 0 ? (
                    <div className="chart-placeholder">
                      No customer segment data available.
                    </div>
                  ) : (
                    <div style={{ width: '100%', height: 280, marginTop: 20 }}>
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={segmentData}
                            dataKey="customer_count"
                            nameKey="rfm_segment"
                            cx="50%"
                            cy="45%"
                            innerRadius={65}
                            outerRadius={95}
                            paddingAngle={3}
                            stroke="none"
                          >
                            {segmentData.map((segment, index) => (
                              <Cell
                                key={segment.rfm_segment}
                                fill={
                                  segmentColors[index % segmentColors.length]
                                }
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
                              <span
                                style={{
                                  color: '#aab5cc',
                                  fontSize: 11,
                                }}
                              >
                                {value}
                              </span>
                            )}
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </article>
              </section>

              <div className="dashboard-footer">
                <span>
                  <Activity size={13} />
                  InsightPulse AI Analytics
                </span>
                <span>Data sourced from your PostgreSQL database</span>
              </div>
            </>
          ) : activePage === 'Regional Analytics' ? (
            <>
              <section className="dashboard-welcome">
                <div className="welcome-content">
                  <div className="welcome-tag">
                    <Globe2 size={13} />
                    GLOBAL BUSINESS PERFORMANCE
                  </div>
                  <h2>Explore your markets.</h2>
                  <p>
                    Compare revenue, orders and customer activity across
                    countries using your actual transaction data.
                  </p>
                </div>

                <div className="welcome-visual">
                  <div className="welcome-orbit orbit-one" />
                  <div className="welcome-orbit orbit-two" />
                  <div className="welcome-orbit orbit-three" />
                  <div className="welcome-visual-icon">
                    <Globe2 size={34} />
                  </div>
                </div>
              </section>

              <section className="section-heading">
                <div>
                  <h2>Regional performance</h2>
                  <p>Country-wise business metrics</p>
                </div>

                <div
                  className={`connection-status ${
                    regionsError ? 'connection-error' : ''
                  }`}
                >
                  <span className="connection-dot" />
                  {regionsLoading
                    ? 'Loading regions...'
                    : regionsError
                      ? 'Connection error'
                      : `${regionData.length} countries loaded`}
                </div>
              </section>

              {regionsError && (
                <div className="error-banner">
                  Unable to load regional data. Check your backend connection.
                  <button onClick={() => refetchRegions()}>Try again</button>
                </div>
              )}

              {!regionsLoading && !regionsError && regionData.length > 0 && (
                <>
                  <section className="metric-grid">
                    <article className="metric-card">
                      <div className="metric-card-top">
                        <span className="metric-label">Countries</span>
                        <div className="metric-icon">
                          <Globe2 size={18} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {formatNumber(regionData.length)}
                      </div>
                      <div className="metric-card-footer">
                        <span>Markets represented</span>
                      </div>
                    </article>

                    <article className="metric-card">
                      <div className="metric-card-top">
                        <span className="metric-label">Regional Revenue</span>
                        <div className="metric-icon">
                          <BarChart3 size={18} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {formatRevenue(totalRegionalRevenue)}
                      </div>
                      <div className="metric-card-footer">
                        <span>Combined country revenue</span>
                      </div>
                    </article>

                    <article className="metric-card">
                      <div className="metric-card-top">
                        <span className="metric-label">Regional Orders</span>
                        <div className="metric-icon">
                          <ShoppingCart size={18} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {formatNumber(totalRegionalOrders)}
                      </div>
                      <div className="metric-card-footer">
                        <span>Orders across countries</span>
                      </div>
                    </article>

                    <article className="metric-card">
                      <div className="metric-card-top">
                        <span className="metric-label">Top Market</span>
                        <div className="metric-icon">
                          <ArrowUpRight size={18} />
                        </div>
                      </div>
                      <div
                        className="metric-value"
                        style={{ fontSize: 'clamp(17px, 2vw, 25px)' }}
                      >
                        {topRegion?.country ?? '—'}
                      </div>
                      <div className="metric-card-footer">
                        <span>Highest revenue</span>
                      </div>
                    </article>
                  </section>

                  <section className="analytics-grid">
                    <article className="analytics-panel revenue-panel">
                      <div className="panel-heading">
                        <div>
                          <h3>Revenue by country</h3>
                          <p>Top 10 markets by revenue</p>
                        </div>
                        <span className="chart-period">Top 10</span>
                      </div>

                      <div style={{ width: '100%', height: 340, marginTop: 20 }}>
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart
                            data={sortedRegions.slice(0, 10)}
                            layout="vertical"
                            margin={{
                              top: 5,
                              right: 20,
                              left: 15,
                              bottom: 5,
                            }}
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
                              dataKey="country"
                              width={105}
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
                              barSize={17}
                            />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </article>

                    <article className="analytics-panel customer-panel">
                      <div className="panel-heading">
                        <div>
                          <h3>Market contribution</h3>
                          <p>Revenue distribution</p>
                        </div>
                        <span className="chart-period">By country</span>
                      </div>

                      <div style={{ width: '100%', height: 340, marginTop: 20 }}>
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={sortedRegions.slice(0, 7)}
                              dataKey="total_revenue"
                              nameKey="country"
                              cx="50%"
                              cy="45%"
                              innerRadius={65}
                              outerRadius={105}
                              paddingAngle={3}
                              stroke="none"
                            >
                              {sortedRegions.slice(0, 7).map((region, index) => (
                                <Cell
                                  key={region.country}
                                  fill={
                                    segmentColors[index % segmentColors.length]
                                  }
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
                                formatRevenue(Number(value)),
                                'Revenue',
                              ]}
                            />
                            <Legend
                              verticalAlign="bottom"
                              iconType="circle"
                              formatter={(value) => (
                                <span
                                  style={{
                                    color: '#aab5cc',
                                    fontSize: 11,
                                  }}
                                >
                                  {value}
                                </span>
                              )}
                            />
                          </PieChart>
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
                        <h3>Country performance</h3>
                        <p>Detailed breakdown of all available markets</p>
                      </div>

                      <div className="region-search">
                        <Search size={15} />
                        <input
                          value={regionSearch}
                          onChange={(event) =>
                            setRegionSearch(event.target.value)
                          }
                          placeholder="Search country..."
                        />
                      </div>
                    </div>

                    <div style={{ overflowX: 'auto', marginTop: 20 }}>
                      <table className="region-table">
                        <thead>
                          <tr>
                            <th>Country</th>
                            <th>Revenue</th>
                            <th>Orders</th>
                            <th>Customers</th>
                            <th>Revenue share</th>
                          </tr>
                        </thead>
                        <tbody>
                          {filteredRegions.map((region, index) => (
                            <tr key={region.country}>
                              <td>
                                <span className="region-rank">
                                  {index + 1}
                                </span>
                                <strong>{region.country}</strong>
                              </td>
                              <td>
                                {formatRevenue(region.total_revenue)}
                              </td>
                              <td>{formatNumber(region.total_orders)}</td>
                              <td>{formatNumber(region.total_customers)}</td>
                              <td>
                                <div className="region-share">
                                  <div className="region-share-track">
                                    <div
                                      className="region-share-fill"
                                      style={{
                                        width: `${
                                          totalRegionalRevenue > 0
                                            ? (region.total_revenue /
                                                totalRegionalRevenue) *
                                              100
                                            : 0
                                        }%`,
                                      }}
                                    />
                                  </div>
                                  <span>
                                    {totalRegionalRevenue > 0
                                      ? (
                                          (region.total_revenue /
                                            totalRegionalRevenue) *
                                          100
                                        ).toFixed(1)
                                      : '0.0'}
                                    %
                                  </span>
                                </div>
                              </td>
                            </tr>
                          ))}

                          {filteredRegions.length === 0 && (
                            <tr>
                              <td colSpan={5}>
                                No matching countries found.
                              </td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </div>
                  </article>
                </>
              )}

              {!regionsLoading && !regionsError && regionData.length === 0 && (
                <div className="chart-placeholder">
                  No regional data is currently available.
                </div>
              )}

              {regionsLoading && (
                <div className="chart-placeholder">
                  Loading regional analytics...
                </div>
              )}

              <div className="dashboard-footer">
                <span>
                  <Globe2 size={13} />
                  InsightPulse AI Regional Analytics
                </span>
                <span>Data sourced from your PostgreSQL database</span>
              </div>
            </>

          ) : activePage === 'Revenue Intelligence' ? (
            <RevenueIntelligence />
          ) : activePage === 'Product Performance' ? (
            <ProductPerformance />
          ) : (
            <section className="page-placeholder">
              <div className="placeholder-icon">
                <Sparkles size={28} />
              </div>
              <h2>{activePage}</h2>
              <p>
                This workspace is ready for the next analytics module.
                Your overview and regional analytics are available.
              </p>
              <button
                className="date-filter"
                onClick={() => setActivePage('Overview')}
              >
                <LayoutDashboard size={15} />
                Back to Overview
              </button>
            </section>
          )}
        </div>
      </main>
    </div>
  )
}

export default App
