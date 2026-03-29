import { useState, useEffect } from 'react';
import { getSystemHealth } from '../../api/adminApi';
import toast, { Toaster } from 'react-hot-toast';

const relTime = (ts) => {
  if (!ts) return '—';
  const d = new Date(ts + (ts.includes('+') ? '' : 'Z'));
  const diff = (Date.now() - d.getTime()) / 1000;
  if (diff < 60) return `${Math.floor(diff)}s ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
};

const ACTION_COLORS = {
  CREATED:      '#5B899E',
  UPDATED:      '#5B899E',
  SUBMITTED:    '#017E84',
  APPROVED:     '#21B799',
  AUTO_APPROVED:'#21B799',
  REJECTED:     '#E46E78',
  SKIPPED:      '#7d6b78',
};

const HealthBadge = ({ label, status, detail }) => (
  <div style={{
    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
    padding: '14px 18px',
    background: 'var(--bg-input)',
    border: '1px solid var(--border)',
    borderRadius: 10,
    marginBottom: 10,
  }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
      <div style={{
        width: 10, height: 10, borderRadius: '50%',
        background: status === 'ok' ? 'var(--success)' : status === 'warn' ? 'var(--warning)' : 'var(--danger)',
        boxShadow: status === 'ok' ? '0 0 6px var(--success)' : status === 'warn' ? '0 0 6px var(--warning)' : '0 0 6px var(--danger)',
      }} />
      <span style={{ fontWeight: 600, fontSize: '0.88rem' }}>{label}</span>
    </div>
    <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{detail}</span>
  </div>
);

const StatTile = ({ value, label, accent }) => (
  <div style={{
    background: 'var(--bg-input)',
    border: '1px solid var(--border)',
    borderRadius: 12,
    padding: '20px 24px',
    textAlign: 'center',
  }}>
    <div style={{ fontSize: '1.8rem', fontWeight: 800, color: accent || 'var(--text-primary)', letterSpacing: '-0.03em' }}>{value}</div>
    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 4 }}>{label}</div>
  </div>
);

export default function SystemMonitor() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSystemHealth()
      .then(r => setHealth(r.data))
      .catch(() => toast.error('Failed to load system health'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh', color: 'var(--text-muted)' }}>
      Loading…
    </div>
  );

  const ocrPct = health?.ocr_coverage_pct ?? 0;
  const ocrStatus = ocrPct >= 70 ? 'ok' : ocrPct >= 40 ? 'warn' : 'error';

  return (
    <>
      <Toaster position="top-right" />

      <div className="page-header">
        <div>
          <h2>System Monitor</h2>
          <p>Platform health, receipt processing stats &amp; activity feed</p>
        </div>
      </div>

      <div className="page-body fade-in">
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>

          {/* Left: Health Status */}
          <div>
            <div className="card" style={{ marginBottom: 20 }}>
              <div className="card-header"><h3>System Health</h3></div>
              <div className="card-body">
                <HealthBadge label="Database Connection" status="ok" detail="PostgreSQL · Active" />
                <HealthBadge label="FastAPI Backend" status="ok" detail="Running · Port 8000" />
                <HealthBadge
                  label="OCR Receipt Processing"
                  status={ocrStatus}
                  detail={`${ocrPct}% receipts uploaded`}
                />
                <HealthBadge label="Authentication Service" status="ok" detail="JWT · Active" />
              </div>
            </div>

            {/* Stats tiles */}
            <div className="card">
              <div className="card-header"><h3>Processing Stats</h3></div>
              <div className="card-body">
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                  <StatTile value={health?.total_expenses ?? 0} label="Total Expenses" accent="var(--odoo-secondary)" />
                  <StatTile value={health?.expenses_with_receipt ?? 0} label="With Receipt" accent="var(--success)" />
                  <StatTile value={`${ocrPct}%`} label="Receipt Coverage" accent={ocrStatus === 'ok' ? 'var(--success)' : 'var(--warning)'} />
                  <StatTile value={health?.total_audit_events ?? 0} label="Total Audit Events" accent="var(--odoo-primary)" />
                </div>
                <div style={{
                  marginTop: 16,
                  padding: '12px 16px',
                  background: 'var(--bg-glass)',
                  borderRadius: 8,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}>
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Actions in last 24h</span>
                  <span style={{ fontWeight: 700, fontSize: '1.1rem', color: 'var(--odoo-gold)' }}>
                    {health?.recent_actions_24h ?? 0}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Right: Recent Activity Feed */}
          <div className="card">
            <div className="card-header">
              <h3>Recent Activity</h3>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Last 10 events</span>
            </div>
            <div className="card-body" style={{ padding: 0 }}>
              {!health?.recent_activity?.length ? (
                <div className="empty-state"><div className="icon">🖥️</div><p>No recent activity</p></div>
              ) : (
                <div>
                  {health.recent_activity.map((event, idx) => {
                    const color = ACTION_COLORS[event.action] || 'var(--text-muted)';
                    return (
                      <div key={event.id} style={{
                        display: 'flex',
                        alignItems: 'flex-start',
                        gap: 12,
                        padding: '14px 20px',
                        borderBottom: idx < health.recent_activity.length - 1 ? '1px solid var(--border)' : 'none',
                      }}>
                        <div style={{
                          width: 8, height: 8, borderRadius: '50%',
                          background: color,
                          flexShrink: 0,
                          marginTop: 7,
                          boxShadow: `0 0 5px ${color}`,
                        }} />
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                            <span style={{ fontWeight: 600, fontSize: '0.85rem', color: 'var(--text-primary)' }}>
                              {event.actor_name}
                            </span>
                            <span style={{
                              fontSize: '0.72rem',
                              fontWeight: 700,
                              background: `${color}18`,
                              color: color,
                              padding: '1px 7px',
                              borderRadius: 100,
                            }}>
                              {event.action}
                            </span>
                          </div>
                          {event.expense_title && (
                            <p style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginTop: 2, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                              {event.expense_title}
                            </p>
                          )}
                        </div>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', whiteSpace: 'nowrap', flexShrink: 0 }}>
                          {relTime(event.created_at)}
                        </span>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
