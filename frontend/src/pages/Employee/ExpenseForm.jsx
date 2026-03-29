import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { createExpense, getExpense, updateExpense, submitExpense, uploadReceipt } from '../../api/expenseApi';
import { parseReceipt } from '../../api/ocrApi';
import { HiOutlineUpload, HiOutlinePhotograph } from 'react-icons/hi';
import toast, { Toaster } from 'react-hot-toast';

const categories = ['Travel', 'Meals', 'Accommodation', 'Transportation', 'Office Supplies', 'Software', 'Training', 'Client Entertainment', 'Utilities', 'Other'];
const paidByOptions = ['Cash', 'Company Card', 'Personal Card', 'Bank Transfer', 'Other'];

export default function ExpenseForm() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: '', description: '', expense_date: new Date().toISOString().split('T')[0],
    category: 'Travel', paid_by: 'Cash', amount: '', currency: user?.base_currency || 'INR'
  });
  const [expense, setExpense] = useState(null);
  const [loading, setLoading] = useState(false);
  const [ocrLoading, setOcrLoading] = useState(false);
  const isView = !!id;
  const isReadOnly = expense && expense.status !== 'draft';

  useEffect(() => {
    if (id) loadExpense();
  }, [id]);

  const loadExpense = async () => {
    try {
      const res = await getExpense(id);
      setExpense(res.data);
      setForm({
        title: res.data.title, description: res.data.description || '',
        expense_date: res.data.expense_date, category: res.data.category,
        paid_by: res.data.paid_by, amount: res.data.amount, currency: res.data.currency
      });
    } catch { toast.error('Failed to load expense'); }
  };

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const handleSave = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (id) {
        await updateExpense(id, form);
        toast.success('Expense updated');
        loadExpense();
      } else {
        const res = await createExpense({ ...form, amount: parseFloat(form.amount) });
        toast.success('Expense created as draft');
        navigate(`/expenses/${res.data.id}`);
      }
    } catch (err) { toast.error(err.response?.data?.detail || 'Save failed'); }
    finally { setLoading(false); }
  };

  const handleSubmit = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const res = await submitExpense(id);
      toast.success(res.data.message);
      loadExpense();
    } catch (err) { toast.error(err.response?.data?.detail || 'Submit failed'); }
    finally { setLoading(false); }
  };

  const handleReceipt = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (id) {
      try {
        await uploadReceipt(id, file);
        toast.success('Receipt uploaded');
        loadExpense();
      } catch { toast.error('Upload failed'); }
    }

    setOcrLoading(true);
    try {
      const res = await parseReceipt(file);
      if (res.data.success) {
        const updates = {};
        if (res.data.amount) updates.amount = res.data.amount;
        if (res.data.currency) updates.currency = res.data.currency;
        if (res.data.merchant) updates.title = res.data.merchant;
        setForm((prev) => ({ ...prev, ...updates }));
        toast.success('Receipt parsed successfully');
      } else {
        toast.error(res.data.error || 'Could not parse receipt');
      }
    } catch { toast.error('OCR parsing failed'); }
    finally { setOcrLoading(false); }
  };

  return (
    <>
      <Toaster position="top-right" />
      <div className="page-header">
        <h2>{isView ? (isReadOnly ? 'Expense Details' : 'Edit Expense') : 'New Expense'}</h2>
        <p>{isReadOnly ? `Status: ${expense?.status}` : 'Fill in the details below'}</p>
      </div>

      <div className="page-body fade-in">
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '24px' }}>
          <div className="card">
            <div className="card-body">
              <form onSubmit={handleSave}>
                <div className="form-group">
                  <label>Title / Description</label>
                  <input className="form-control" value={form.title} onChange={set('title')} required disabled={isReadOnly} placeholder="Expense title" />
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Date</label>
                    <input className="form-control" type="date" value={form.expense_date} onChange={set('expense_date')} required disabled={isReadOnly} />
                  </div>
                  <div className="form-group">
                    <label>Category</label>
                    <select className="form-control" value={form.category} onChange={set('category')} disabled={isReadOnly}>
                      {categories.map((c) => <option key={c} value={c}>{c}</option>)}
                    </select>
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Paid By</label>
                    <select className="form-control" value={form.paid_by} onChange={set('paid_by')} disabled={isReadOnly}>
                      {paidByOptions.map((p) => <option key={p} value={p}>{p}</option>)}
                    </select>
                  </div>
                  <div className="form-group">
                    <label>Currency</label>
                    <select className="form-control" value={form.currency} onChange={set('currency')} disabled={isReadOnly}>
                      {['INR', 'USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'SGD', 'CHF', 'AED'].map((c) => (
                        <option key={c} value={c}>{c}</option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="form-group">
                  <label>Amount</label>
                  <input className="form-control" type="number" step="0.01" value={form.amount} onChange={set('amount')} required disabled={isReadOnly} placeholder="0.00" />
                </div>

                {expense?.converted_amount && expense.currency !== user?.base_currency && (
                  <div style={{ padding: '10px 14px', background: 'var(--accent-glow)', borderRadius: 'var(--radius-md)', marginBottom: '16px', fontSize: '0.85rem' }}>
                    💱 Converted: <strong>{user?.base_currency} {expense.converted_amount.toFixed(2)}</strong> (Rate: {expense.conversion_rate})
                  </div>
                )}

                <div className="form-group">
                  <label>Remarks</label>
                  <textarea className="form-control" value={form.description} onChange={set('description')} disabled={isReadOnly} placeholder="Additional details..." />
                </div>

                {!isReadOnly && (
                  <div style={{ display: 'flex', gap: '10px' }}>
                    <button type="submit" className="btn btn-primary" disabled={loading}>
                      {loading ? 'Saving...' : (id ? 'Update Draft' : 'Save as Draft')}
                    </button>
                    {id && expense?.status === 'draft' && (
                      <button type="button" className="btn btn-success" onClick={handleSubmit} disabled={loading}>Submit for Approval</button>
                    )}
                    <button type="button" className="btn btn-secondary" onClick={() => navigate('/dashboard')}>Cancel</button>
                  </div>
                )}
              </form>
            </div>
          </div>

          <div>
            {!isReadOnly && (
              <div className="card" style={{ marginBottom: '16px' }}>
                <div className="card-header"><h3>Receipt Upload</h3></div>
                <div className="card-body">
                  <label className="upload-area" htmlFor="receipt-upload">
                    <div className="icon"><HiOutlinePhotograph /></div>
                    <p>{ocrLoading ? 'Parsing receipt...' : 'Click to upload receipt'}</p>
                    <p style={{ fontSize: '0.72rem', marginTop: '4px' }}>Supports PDF, PNG, JPG, ZIP</p>
                  </label>
                  <input id="receipt-upload" type="file" accept=".pdf,.png,.jpg,.jpeg,.zip" onChange={handleReceipt} style={{ display: 'none' }} />
                </div>
              </div>
            )}

            {expense?.receipt_url && (
              <div className="card" style={{ marginBottom: '16px' }}>
                <div className="card-header"><h3>Receipt</h3></div>
                <div className="card-body">
                  <img src={`http://localhost:8000${expense.receipt_url}`} alt="Receipt" style={{ width: '100%', borderRadius: 'var(--radius-md)' }} />
                </div>
              </div>
            )}

            {expense?.audit_logs?.length > 0 && (
              <div className="card">
                <div className="card-header"><h3>Audit Trail</h3></div>
                <div className="card-body audit-log">
                  {expense.audit_logs.map((log) => (
                    <div key={log.id} className="audit-entry">
                      <div className={`audit-dot ${log.action}`} />
                      <div className="audit-content">
                        <h5>{log.actor_name} — {log.action}</h5>
                        <p>{log.details}</p>
                        <p>{log.created_at}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {expense?.approval_steps?.length > 0 && (
              <div className="card" style={{ marginTop: '16px' }}>
                <div className="card-header"><h3>Approval Status</h3></div>
                <div className="card-body">
                  {expense.approval_steps.map((step) => (
                    <div key={step.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
                      <div>
                        <div style={{ fontSize: '0.85rem', fontWeight: 500 }}>{step.approver_name}</div>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{step.approver_email}</div>
                      </div>
                      <span className={`badge ${step.status}`}><span className="badge-dot" />{step.status}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
