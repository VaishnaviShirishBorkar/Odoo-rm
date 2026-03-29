import { useState, useEffect, useCallback } from 'react';
import {
  HiOutlineSearch, HiOutlineChevronLeft, HiOutlineChevronRight,
  HiOutlineDocumentAdd, HiOutlinePencilAlt, HiOutlinePaperAirplane,
  HiOutlineCheckCircle, HiOutlineLightningBolt, HiOutlineXCircle, 
  HiOutlineFastForward, HiOutlineClipboardList, HiOutlineTag
} from 'react-icons/hi';
import { getAuditTrail } from '../../api/adminApi';
import toast, { Toaster } from 'react-hot-toast';

const ACTION_OPTIONS = ['', 'CREATED', 'UPDATED', 'SUBMITTED', 'APPROVED', 'REJECTED', 'AUTO_APPROVED', 'SKIPPED'];

const ACTION_META = {
  CREATED:      { color: 'var(--info)',    dot: <HiOutlineDocumentAdd />, label: 'Created' },
  UPDATED:      { color: 'var(--info)',    dot: <HiOutlinePencilAlt />, label: 'Updated' },
  SUBMITTED:    { color: '#017E84',        dot: <HiOutlinePaperAirplane />, label: 'Submitted' },
  APPROVED:     { color: 'var(--success)', dot: <HiOutlineCheckCircle />, label: 'Approved' },
  AUTO_APPROVED:{ color: 'var(--success)', dot: <HiOutlineLightningBolt />, label: 'Auto-Approved' },
  REJECTED:     { color: 'var(--danger)',  dot: <HiOutlineXCircle />, label: 'Rejected' },
  SKIPPED:      { color: 'var(--text-muted)', dot: <HiOutlineFastForward />, label: 'Skipped' },
};

const relTime = (ts) => {
  const d = new Date(ts + (ts.includes('+') ? '' : 'Z'));
  const diff = (Date.now() - d.getTime()) / 1000;
  if (diff < 60) return `${Math.floor(diff)}s ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
};

export default function AuditTrail() {
  const [data, setData] = useState({ items: [], total: 0, pages: 1, page: 1 });
  const [filters, setFilters] = useState({ action: '', search: '', date_from: '', date_to: '' });
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);

  const load = useCallback(async (p = 1) => {
    setLoading(true);
    try {
      const res = await getAuditTrail({ ...filters, page: p, limit: 30 });
      setData(res.data);
      setPage(p);
    } catch {
      toast.error('Failed to load audit trail');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => { load(1); }, [load]);

  const setFilter = (k, v) => setFilters(f => ({ ...f, [k]: v }));

  return (
    <>
      <Toaster position="top-right" />

      <div className="page-header">
        <div>
          <h2>Audit Trail</h2>
          <p>Full activity history across all employees and managers</p>
        </div>
      </div>

      <div className="page-body fade-in">
        {/* Filters */}
        <div className="card" style={{ marginBottom: 20 }}>
          <div className="card-body">
            <form onSubmit={e => { e.preventDefault(); load(1); }}
              style={{ display: 'flex', flexWrap: 'wrap', gap: 12, alignItems: 'flex-end' }}>

              <div className="form-group" style={{ margin: 0, flex: '1 1 200px' }}>
                <label>Search</label>
                <div style={{ position: 'relative' }}>
                  <HiOutlineSearch style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                  <input
                    className="form-control"
                    style={{ paddingLeft: 32 }}
                    placeholder="Actor name, action, details…"
                    value={filters.search}
                    onChange={e => setFilter('search', e.target.value)}
                  />
                </div>
              </div>

              <div className="form-group" style={{ margin: 0, flex: '0 0 160px' }}>
                <label>Action Type</label>
                <select className="form-control" value={filters.action} onChange={e => setFilter('action', e.target.value)}>
                  {ACTION_OPTIONS.map(a => <option key={a} value={a}>{a || 'All Actions'}</option>)}
                </select>
              </div>

              <div className="form-group" style={{ margin: 0, flex: '0 0 140px' }}>
                <label>From</label>
                <input type="date" className="form-control" value={filters.date_from} onChange={e => setFilter('date_from', e.target.value)} />
              </div>

              <div className="form-group" style={{ margin: 0, flex: '0 0 140px' }}>
                <label>To</label>
                <input type="date" className="form-control" value={filters.date_to} onChange={e => setFilter('date_to', e.target.value)} />
              </div>

              <div style={{ display: 'flex', gap: 8 }}>
                <button type="submit" className="btn btn-primary">Filter</button>
                <button type="button" className="btn btn-secondary" onClick={() => setFilters({ action: '', search: '', date_from: '', date_to: '' })}>
                  Clear
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Timeline */}
        <div className="card">
          <div className="card-header">
            <h3>Activity Log</h3>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{data.total} events</span>
          </div>
          <div className="card-body" style={{ padding: '8px 20px' }}>
            {loading ? (
              <div style={{ padding: 32, textAlign: 'center', color: 'var(--text-muted)' }}>Loading…</div>
            ) : data.items.length === 0 ? (
              <div className="empty-state"><div className="icon" style={{ fontSize: '2rem' }}><HiOutlineClipboardList /></div><h4>No audit events</h4><p>Activity will appear here</p></div>
            ) : (
              <div className="audit-timeline">
                {data.items.map((log, idx) => {
                  const meta = ACTION_META[log.action] || { color: 'var(--text-muted)', dot: '•', label: log.action };
                  return (
                    <div key={log.id} className="audit-timeline-row" style={{
                      display: 'grid',
                      gridTemplateColumns: '40px 1fr',
                      gap: 12,
                      padding: '12px 0',
                      borderBottom: idx < data.items.length - 1 ? '1px solid var(--border)' : 'none',
                    }}>
                      {/* Icon column */}
                      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 2 }}>
                        <div style={{
                          width: 32, height: 32,
                          borderRadius: '50%',
                          background: `${meta.color}18`,
                          border: `2px solid ${meta.color}40`,
                          display: 'flex', alignItems: 'center', justifyContent: 'center',
                          fontSize: '0.9rem',
                          flexShrink: 0,
                        }}>
                          {meta.dot}
                        </div>
                        {idx < data.items.length - 1 && (
                          <div style={{ flex: 1, width: 2, background: 'var(--border)', marginTop: 6, minHeight: 20, borderRadius: 1 }} />
                        )}
                      </div>

                      {/* Content column */}
                      <div>
                        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 12 }}>
                          <div>
                            <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.88rem' }}>
                              {log.actor_name}
                            </span>
                            {' '}
                            <span style={{ color: meta.color, fontWeight: 600, fontSize: '0.82rem' }}>
                              {meta.label}
                            </span>
                            {' '}
                            <span style={{ color: 'var(--text-secondary)', fontSize: '0.82rem' }}>
                              expense
                            </span>
                          </div>
                          <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', whiteSpace: 'nowrap', marginTop: 2 }}>
                            {relTime(log.created_at)}
                          </span>
                        </div>

                        {log.expense_title && (
                          <div style={{
                            marginTop: 4,
                            background: 'var(--bg-glass)',
                            padding: '4px 10px',
                            borderRadius: 6,
                            fontSize: '0.78rem',
                            color: 'var(--text-secondary)',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '4px'
                          }}>
                            <HiOutlineTag /> {log.expense_title}
                          </div>
                        )}

                        {log.details && (
                          <p style={{ marginTop: 4, fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                            {log.details}
                          </p>
                        )}

                        <p style={{ marginTop: 3, fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                          {log.actor_email}
                        </p>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {data.pages > 1 && !loading && (
            <div style={{ padding: '12px 20px', borderTop: '1px solid var(--border)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                Page {data.page} of {data.pages} · {data.total} total events
              </span>
              <div style={{ display: 'flex', gap: 8 }}>
                <button className="btn btn-sm btn-secondary" onClick={() => load(page - 1)} disabled={page <= 1}>
                  <HiOutlineChevronLeft />
                </button>
                <button className="btn btn-sm btn-secondary" onClick={() => load(page + 1)} disabled={page >= data.pages}>
                  <HiOutlineChevronRight />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
