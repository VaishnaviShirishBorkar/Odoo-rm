import { useState, useEffect, useCallback } from 'react';
import { HiOutlineSearch, HiOutlineDownload, HiOutlineChevronLeft, HiOutlineChevronRight, HiOutlineEye } from 'react-icons/hi';
import { getAdminExpenses, getAdminCategories } from '../../api/adminApi';
import toast, { Toaster } from 'react-hot-toast';

const STATUS_OPTIONS = ['', 'draft', 'submitted', 'pending', 'approved', 'rejected'];

const fmt = (n) => {
  if (!n && n !== 0) return '—';
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);
};

function ExpenseDetailModal({ expense, onClose }) {
  if (!expense) return null;
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()} style={{ maxWidth: 600 }}>
        <div className="modal-header">
          <h3>Expense #{expense.id.slice(0, 8)}</h3>
          <button type="button" className="btn btn-sm btn-secondary" onClick={onClose}>&times;</button>
        </div>
        <div className="modal-body">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            {[
              ['Employee', expense.employee_name],
              ['Email', expense.employee_email],
              ['Title', expense.title],
              ['Category', expense.category],
              ['Amount', `${expense.currency} ${expense.amount}`],
              ['Converted', fmt(expense.converted_amount)],
              ['Paid By', expense.paid_by],
              ['Date', expense.expense_date],
              ['Status', expense.status],
              ['Submitted', expense.created_at?.split('T')[0]],
            ].map(([k, v]) => (
              <div key={k}>
                <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 3 }}>{k}</p>
                <p style={{ fontSize: '0.88rem', fontWeight: 500 }}>{v || '—'}</p>
              </div>
            ))}
          </div>
          {expense.receipt_url && (
            <div style={{ marginTop: 16 }}>
              <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginBottom: 6 }}>RECEIPT</p>
              <a href={`http://localhost:8000${expense.receipt_url}`} target="_blank" rel="noopener noreferrer" className="btn btn-secondary btn-sm">
                View Receipt
              </a>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ExpenseOversight() {
  const [data, setData] = useState({ items: [], total: 0, pages: 1, page: 1 });
  const [categories, setCategories] = useState([]);
  const [filters, setFilters] = useState({ status: '', category: '', search: '', date_from: '', date_to: '' });
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    getAdminCategories().then(r => setCategories(r.data)).catch(() => {});
  }, []);

  const load = useCallback(async (p = 1) => {
    setLoading(true);
    try {
      const res = await getAdminExpenses({ ...filters, page: p, limit: 20 });
      setData(res.data);
      setPage(p);
    } catch {
      toast.error('Failed to load expenses');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => { load(1); }, [load]);

  const handleSearch = (e) => {
    e.preventDefault();
    load(1);
  };

  const exportCSV = () => {
    const rows = data.items;
    if (rows.length === 0) { toast.error('No data to export'); return; }
    const headers = ['Employee', 'Email', 'Title', 'Category', 'Amount', 'Currency', 'Converted (INR)', 'Date', 'Status', 'Paid By'];
    const csvRows = [
      headers.join(','),
      ...rows.map(r => [
        `"${r.employee_name}"`, `"${r.employee_email}"`, `"${r.title}"`, `"${r.category}"`,
        r.amount, r.currency, r.converted_amount, r.expense_date, r.status, r.paid_by
      ].join(','))
    ];
    const blob = new Blob([csvRows.join('\n')], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `expenses_export_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success('CSV exported');
  };

  const setFilter = (key, val) => setFilters(f => ({ ...f, [key]: val }));

  return (
    <>
      <Toaster position="top-right" />
      {selected && <ExpenseDetailModal expense={selected} onClose={() => setSelected(null)} />}

      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2>Expense Oversight</h2>
          <p>All reimbursement requests across the organisation</p>
        </div>
        <button className="btn btn-secondary" onClick={exportCSV}>
          <HiOutlineDownload /> Export CSV
        </button>
      </div>

      <div className="page-body fade-in">
        {/* Filters */}
        <div className="card" style={{ marginBottom: 20 }}>
          <div className="card-body">
            <form onSubmit={handleSearch} style={{ display: 'flex', flexWrap: 'wrap', gap: 12, alignItems: 'flex-end' }}>
              <div className="form-group" style={{ margin: 0, flex: '1 1 200px' }}>
                <label>Search</label>
                <div style={{ position: 'relative' }}>
                  <HiOutlineSearch style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                  <input
                    className="form-control"
                    style={{ paddingLeft: 32 }}
                    placeholder="Employee name, title…"
                    value={filters.search}
                    onChange={e => setFilter('search', e.target.value)}
                  />
                </div>
              </div>

              <div className="form-group" style={{ margin: 0, flex: '0 0 140px' }}>
                <label>Status</label>
                <select className="form-control" value={filters.status} onChange={e => setFilter('status', e.target.value)}>
                  {STATUS_OPTIONS.map(s => <option key={s} value={s}>{s || 'All Statuses'}</option>)}
                </select>
              </div>

              <div className="form-group" style={{ margin: 0, flex: '0 0 150px' }}>
                <label>Category</label>
                <select className="form-control" value={filters.category} onChange={e => setFilter('category', e.target.value)}>
                  <option value="">All Categories</option>
                  {categories.map(c => <option key={c} value={c}>{c}</option>)}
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
                <button type="submit" className="btn btn-primary">Search</button>
                <button type="button" className="btn btn-secondary" onClick={() => {
                  setFilters({ status: '', category: '', search: '', date_from: '', date_to: '' });
                }}>Clear</button>
              </div>
            </form>
          </div>
        </div>

        {/* Table */}
        <div className="card">
          <div className="card-header">
            <h3>Results</h3>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{data.total} record{data.total !== 1 ? 's' : ''}</span>
          </div>
          <div className="card-body table-container" style={{ padding: 0 }}>
            {loading ? (
              <div style={{ padding: 32, textAlign: 'center', color: 'var(--text-muted)' }}>Loading…</div>
            ) : data.items.length === 0 ? (
              <div className="empty-state"><div className="icon">🧾</div><h4>No expenses found</h4><p>Try adjusting filters</p></div>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Employee</th>
                    <th>Title</th>
                    <th>Category</th>
                    <th>Date</th>
                    <th>Amount</th>
                    <th>Status</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map(e => (
                    <tr key={e.id}>
                      <td>
                        <div style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.85rem' }}>{e.employee_name}</div>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{e.employee_email}</div>
                      </td>
                      <td style={{ maxWidth: 180, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{e.title}</td>
                      <td>
                        <span style={{ background: 'var(--bg-glass)', padding: '2px 8px', borderRadius: 100, fontSize: '0.72rem', color: 'var(--text-secondary)' }}>
                          {e.category}
                        </span>
                      </td>
                      <td>{e.expense_date}</td>
                      <td>
                        <div style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.85rem' }}>{fmt(e.converted_amount)}</div>
                        {e.currency !== 'INR' && (
                          <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{e.currency} {e.amount}</div>
                        )}
                      </td>
                      <td>
                        <span className={`badge ${e.status}`}>
                          <span className="badge-dot" />{e.status}
                        </span>
                      </td>
                      <td>
                        <button className="btn btn-sm btn-secondary" onClick={() => setSelected(e)} title="View details">
                          <HiOutlineEye />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          {/* Pagination */}
          {data.pages > 1 && !loading && (
            <div style={{ padding: '12px 20px', borderTop: '1px solid var(--border)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                Page {data.page} of {data.pages}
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
