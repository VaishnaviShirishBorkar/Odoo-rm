import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { getExpenses, getExpenseSummary } from '../../api/expenseApi';
import { HiOutlineDocumentText, HiOutlineClock, HiOutlineCheckCircle, HiOutlineXCircle, HiOutlinePlus } from 'react-icons/hi';
import toast, { Toaster } from 'react-hot-toast';

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [expenses, setExpenses] = useState([]);
  const [summary, setSummary] = useState(null);
  const [filter, setFilter] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, [filter]);

  const loadData = async () => {
    try {
      const [expRes, sumRes] = await Promise.all([
        getExpenses(filter || undefined),
        getExpenseSummary()
      ]);
      setExpenses(expRes.data);
      setSummary(sumRes.data);
    } catch (err) {
      toast.error('Failed to load data');
    } finally { setLoading(false); }
  };

  return (
    <>
      <Toaster position="top-right" />
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2>Dashboard</h2>
          <p>Welcome back, {user?.name}</p>
        </div>
        <button className="btn btn-primary" onClick={() => navigate('/expenses/new')}>
          <HiOutlinePlus /> New Expense
        </button>
      </div>

      <div className="page-body fade-in">
        {summary && (
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-icon draft"><HiOutlineDocumentText /></div>
              <div className="stat-info">
                <h4>{summary.draft_count}</h4>
                <p>Drafts · {user?.base_currency} {summary.draft_total.toFixed(2)}</p>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon pending"><HiOutlineClock /></div>
              <div className="stat-info">
                <h4>{(summary.submitted_count || 0) + (summary.pending_count || 0)}</h4>
                <p>Pending · {user?.base_currency} {((summary.submitted_total || 0) + (summary.pending_total || 0)).toFixed(2)}</p>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon approved"><HiOutlineCheckCircle /></div>
              <div className="stat-info">
                <h4>{summary.approved_count}</h4>
                <p>Approved · {user?.base_currency} {summary.approved_total.toFixed(2)}</p>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon rejected"><HiOutlineXCircle /></div>
              <div className="stat-info">
                <h4>{summary.rejected_count}</h4>
                <p>Rejected · {user?.base_currency} {summary.rejected_total.toFixed(2)}</p>
              </div>
            </div>
          </div>
        )}

        <div className="card">
          <div className="card-header">
            <h3>My Expenses</h3>
            <div style={{ display: 'flex', gap: '8px' }}>
              {['', 'draft', 'pending', 'approved', 'rejected'].map((s) => (
                <button key={s} className={`btn btn-sm ${filter === s ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setFilter(s)}>
                  {s || 'All'}
                </button>
              ))}
            </div>
          </div>
          <div className="card-body table-container">
            {loading ? <p style={{ padding: '20px', color: 'var(--text-muted)' }}>Loading...</p> : expenses.length === 0 ? (
              <div className="empty-state">
                <div className="icon">📋</div>
                <h4>No expenses found</h4>
                <p>Create your first expense report</p>
              </div>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Title</th>
                    <th>Date</th>
                    <th>Category</th>
                    <th>Amount</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {expenses.map((e) => (
                    <tr key={e.id}>
                      <td style={{ color: 'var(--text-primary)', fontWeight: 500 }}>{e.title}</td>
                      <td>{e.expense_date}</td>
                      <td>{e.category}</td>
                      <td>{e.currency} {Number(e.amount).toFixed(2)}</td>
                      <td><span className={`badge ${e.status}`}><span className="badge-dot" />{e.status}</span></td>
                      <td>
                        <button className="btn btn-sm btn-secondary" onClick={() => navigate(`/expenses/${e.id}`)}>View</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
