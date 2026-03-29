import { useState, useEffect } from 'react';
import {
  AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import { HiOutlineCurrencyRupee, HiOutlineClock, HiOutlineCheckCircle, HiOutlineUsers, HiOutlineDocumentReport } from 'react-icons/hi';
import { getAdminOverview, getMonthlyTrend, getCategoryBreakdown, getTopSpenders } from '../../api/adminApi';
import { Link } from 'react-router-dom';

const CATEGORY_COLORS = ['#714B67', '#017E84', '#E4A900', '#21B799', '#5B899E', '#E46E78', '#8d6584', '#02999f'];

const fmt = (n) => {
  if (n >= 100000) return `₹${(n / 100000).toFixed(1)}L`;
  if (n >= 1000) return `₹${(n / 1000).toFixed(1)}K`;
  return `₹${Number(n).toFixed(0)}`;
};

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload?.length) {
    return (
      <div style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)', borderRadius: 8, padding: '10px 14px' }}>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.75rem', marginBottom: 4 }}>{label}</p>
        {payload.map((p, i) => (
          <p key={i} style={{ color: p.color, fontSize: '0.88rem', fontWeight: 600 }}>
            {p.name}: {p.name === 'total' ? fmt(p.value) : p.value}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

const PieTooltip = ({ active, payload }) => {
  if (active && payload?.length) {
    const d = payload[0];
    return (
      <div style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)', borderRadius: 8, padding: '10px 14px' }}>
        <p style={{ color: 'var(--text-primary)', fontSize: '0.85rem', fontWeight: 600 }}>{d.name}</p>
        <p style={{ color: d.payload.fill, fontSize: '0.82rem' }}>{fmt(d.value)}</p>
      </div>
    );
  }
  return null;
};

const KPICard = ({ icon, label, value, sub, color }) => (
  <div className="stat-card" style={{ cursor: 'default' }}>
    <div className="stat-icon" style={{ background: `${color}18`, color }}>
      {icon}
    </div>
    <div className="stat-info">
      <h4>{value}</h4>
      <p>{label}</p>
      {sub && <p style={{ color: 'var(--text-muted)', fontSize: '0.7rem', marginTop: 1 }}>{sub}</p>}
    </div>
  </div>
);

export default function AdminDashboard() {
  const [kpi, setKpi] = useState(null);
  const [trend, setTrend] = useState([]);
  const [categories, setCategories] = useState([]);
  const [topSpenders, setTopSpenders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getAdminOverview(),
      getMonthlyTrend(12),
      getCategoryBreakdown(),
      getTopSpenders(8),
    ]).then(([o, t, c, s]) => {
      setKpi(o.data);
      setTrend(t.data);
      setCategories(c.data);
      setTopSpenders(s.data);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh', color: 'var(--text-muted)' }}>
      <div className="admin-spinner" />
      <span style={{ marginLeft: 12 }}>Loading analytics…</span>
    </div>
  );

  return (
    <>
      <div className="page-header">
        <div>
          <h2>Admin Dashboard</h2>
          <p>Organisation-wide expense analytics &amp; oversight</p>
        </div>
      </div>

      <div className="page-body fade-in">
        {/* KPI Row */}
        <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))' }}>
          <KPICard icon={<HiOutlineDocumentReport />} label="Total Expenses" value={kpi?.total_expenses ?? 0} color="var(--odoo-secondary)" />
          <KPICard icon={<HiOutlineClock />} label="Pending Approvals" value={kpi?.pending_count ?? 0} color="var(--warning)" />
          <KPICard icon={<HiOutlineCheckCircle />} label="Approval Rate" value={`${kpi?.approval_rate ?? 0}%`} color="var(--success)" />
          <KPICard icon={<HiOutlineCurrencyRupee />} label="Total Reimbursed" value={fmt(kpi?.total_reimbursed ?? 0)} sub="Approved expenses" color="var(--odoo-primary)" />
          <KPICard icon={<HiOutlineClock />} label="Avg. Cycle Time" value={`${kpi?.avg_cycle_time_days ?? 0}d`} sub="Submission → Approval" color="var(--info)" />
          <KPICard icon={<HiOutlineUsers />} label="Active Employees" value={kpi?.total_users ?? 0} color="var(--odoo-gold)" />
        </div>

        {/* Charts Row 1 */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 380px', gap: 20, marginBottom: 20 }}>
          {/* Monthly Trend */}
          <div className="card">
            <div className="card-header">
              <h3>Monthly Expense Trend</h3>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Last 12 months</span>
            </div>
            <div className="card-body" style={{ padding: '12px 16px 16px' }}>
              {trend.length === 0 ? (
                <div className="empty-state"><div className="icon">📈</div><p>No data yet</p></div>
              ) : (
                <ResponsiveContainer width="100%" height={240}>
                  <AreaChart data={trend} margin={{ top: 4, right: 8, bottom: 0, left: 8 }}>
                    <defs>
                      <linearGradient id="totalGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#714B67" stopOpacity={0.35} />
                        <stop offset="95%" stopColor="#714B67" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
                    <XAxis dataKey="month" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tickFormatter={v => fmt(v)} tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} width={60} />
                    <Tooltip content={<CustomTooltip />} />
                    <Area type="monotone" dataKey="total" name="total" stroke="#714B67" strokeWidth={2} fill="url(#totalGrad)" />
                  </AreaChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          {/* Category Donut */}
          <div className="card">
            <div className="card-header"><h3>By Category</h3></div>
            <div className="card-body" style={{ padding: '12px 16px 16px' }}>
              {categories.length === 0 ? (
                <div className="empty-state"><div className="icon">🗂️</div><p>No data yet</p></div>
              ) : (
                <>
                  <ResponsiveContainer width="100%" height={180}>
                    <PieChart>
                      <Pie
                        data={categories}
                        dataKey="total"
                        nameKey="category"
                        cx="50%" cy="50%"
                        innerRadius={52}
                        outerRadius={80}
                        paddingAngle={3}
                      >
                        {categories.map((_, i) => (
                          <Cell key={i} fill={CATEGORY_COLORS[i % CATEGORY_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip content={<PieTooltip />} />
                    </PieChart>
                  </ResponsiveContainer>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px 12px', marginTop: 8 }}>
                    {categories.slice(0, 6).map((c, i) => (
                      <div key={c.category} style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
                        <div style={{ width: 8, height: 8, borderRadius: '50%', background: CATEGORY_COLORS[i % CATEGORY_COLORS.length], flexShrink: 0 }} />
                        <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>{c.category}</span>
                      </div>
                    ))}
                  </div>
                </>
              )}
            </div>
          </div>
        </div>

        {/* Charts Row 2 */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 20 }}>
          {/* Top Spenders Bar */}
          <div className="card">
            <div className="card-header">
              <h3>Top Spenders</h3>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>By approved amount</span>
            </div>
            <div className="card-body" style={{ padding: '12px 16px 16px' }}>
              {topSpenders.length === 0 ? (
                <div className="empty-state"><div className="icon">👤</div><p>No data yet</p></div>
              ) : (
                <ResponsiveContainer width="100%" height={240}>
                  <BarChart data={topSpenders} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 60 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" horizontal={false} />
                    <XAxis type="number" tickFormatter={v => fmt(v)} tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis type="category" dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 11 }} axisLine={false} tickLine={false} width={58} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="total_amount" name="total" radius={[0, 4, 4, 0]} maxBarSize={18}>
                      {topSpenders.map((_, i) => (
                        <Cell key={i} fill={CATEGORY_COLORS[i % CATEGORY_COLORS.length]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          {/* Monthly Count Bar */}
          <div className="card">
            <div className="card-header">
              <h3>Expense Volume</h3>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Submissions per month</span>
            </div>
            <div className="card-body" style={{ padding: '12px 16px 16px' }}>
              {trend.length === 0 ? (
                <div className="empty-state"><div className="icon">📊</div><p>No data yet</p></div>
              ) : (
                <ResponsiveContainer width="100%" height={240}>
                  <BarChart data={trend} margin={{ top: 4, right: 8, bottom: 0, left: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
                    <XAxis dataKey="month" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis allowDecimals={false} tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="count" name="count" fill="#017E84" radius={[4, 4, 0, 0]} maxBarSize={28} />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>
        </div>

        {/* Quick Nav */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px,1fr))', gap: 12 }}>
          {[
            { to: '/admin/expenses', label: 'Expense Oversight', emoji: '🧾', desc: 'View all reimbursements' },
            { to: '/admin/users', label: 'User Management', emoji: '👥', desc: 'Manage employees & roles' },
            { to: '/admin/audit', label: 'Audit Trail', emoji: '📋', desc: 'Full activity history' },
            { to: '/admin/rules', label: 'Approval Rules', emoji: '⚙️', desc: 'Configure workflows' },
            { to: '/admin/system', label: 'System Monitor', emoji: '🖥️', desc: 'Health & activity' },
          ].map(item => (
            <Link key={item.to} to={item.to} style={{ textDecoration: 'none' }}>
              <div className="card quick-nav-card" style={{ padding: '16px', cursor: 'pointer' }}>
                <div style={{ fontSize: '1.6rem', marginBottom: 8 }}>{item.emoji}</div>
                <div style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--text-primary)', marginBottom: 3 }}>{item.label}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{item.desc}</div>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </>
  );
}
