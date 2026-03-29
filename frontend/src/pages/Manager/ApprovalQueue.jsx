import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { getPendingApprovals, approveStep, rejectStep } from '../../api/approvalApi';
import { HiOutlineClipboardCheck } from 'react-icons/hi';
import toast, { Toaster } from 'react-hot-toast';

export default function ApprovalQueue() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [approvals, setApprovals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState('');
  const [remarkModal, setRemarkModal] = useState(null);
  const [remarks, setRemarks] = useState('');

  useEffect(() => { loadApprovals(); }, []);

  const loadApprovals = async () => {
    try {
      const res = await getPendingApprovals();
      setApprovals(res.data);
    } catch { toast.error('Failed to load approvals'); }
    finally { setLoading(false); }
  };

  const handleAction = async (stepId, action) => {
    setActionLoading(stepId);
    try {
      const fn = action === 'approve' ? approveStep : rejectStep;
      const res = await fn(stepId, { remarks: remarks || null });
      toast.success(res.data.message);
      setRemarkModal(null);
      setRemarks('');
      loadApprovals();
    } catch (err) { toast.error(err.response?.data?.detail || `${action} failed`); }
    finally { setActionLoading(''); }
  };

  return (
    <>
      <Toaster position="top-right" />
      <div className="page-header">
        <h2>Approval Queue</h2>
        <p>Review and approve pending expense requests</p>
      </div>

      <div className="page-body fade-in">
        <div className="card">
          <div className="card-header">
            <h3>Pending Approvals ({approvals.length})</h3>
          </div>
          <div className="card-body table-container">
            {loading ? <p style={{ padding: '20px', color: 'var(--text-muted)' }}>Loading...</p> : approvals.length === 0 ? (
              <div className="empty-state">
                <div className="icon"><HiOutlineClipboardCheck /></div>
                <h4>All caught up!</h4>
                <p>No pending approvals</p>
              </div>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Subject</th>
                    <th>Requester</th>
                    <th>Category</th>
                    <th>Original Amount</th>
                    <th>Company Amount</th>
                    <th>Date</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {approvals.map((a) => (
                    <tr key={a.step_id}>
                      <td style={{ color: 'var(--text-primary)', fontWeight: 500 }}>
                        <span style={{ cursor: 'pointer' }} onClick={() => navigate(`/expenses/${a.expense_id}`)}>
                          {a.title}
                        </span>
                      </td>
                      <td>
                        <div>{a.employee_name}</div>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{a.employee_email}</div>
                      </td>
                      <td>{a.category}</td>
                      <td>{a.currency} {Number(a.amount).toFixed(2)}</td>
                      <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>
                        {a.converted_amount ? `${user?.base_currency} ${Number(a.converted_amount).toFixed(2)}` : '—'}
                      </td>
                      <td>{a.expense_date}</td>
                      <td>
                        <div className="action-btns">
                          <button className="btn btn-sm btn-success" disabled={actionLoading === a.step_id}
                            onClick={() => { setRemarkModal({ stepId: a.step_id, action: 'approve' }); }}>
                            Approve
                          </button>
                          <button className="btn btn-sm btn-danger" disabled={actionLoading === a.step_id}
                            onClick={() => { setRemarkModal({ stepId: a.step_id, action: 'reject' }); }}>
                            Reject
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>

      {remarkModal && (
        <div className="modal-overlay" onClick={() => setRemarkModal(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>{remarkModal.action === 'approve' ? 'Approve' : 'Reject'} Expense</h3>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>Remarks (optional)</label>
                <textarea className="form-control" value={remarks} onChange={(e) => setRemarks(e.target.value)} placeholder="Add a note..." />
              </div>
            </div>
            <div className="modal-footer">
              <button className="btn btn-secondary" onClick={() => { setRemarkModal(null); setRemarks(''); }}>Cancel</button>
              <button className={`btn ${remarkModal.action === 'approve' ? 'btn-success' : 'btn-danger'}`}
                onClick={() => handleAction(remarkModal.stepId, remarkModal.action)}
                disabled={!!actionLoading}>
                {remarkModal.action === 'approve' ? 'Approve' : 'Reject'}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
