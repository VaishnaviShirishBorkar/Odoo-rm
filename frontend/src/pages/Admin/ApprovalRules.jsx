import { useState, useEffect } from 'react';
import { getApprovalRules, createApprovalRule, updateApprovalRule, deleteApprovalRule } from '../../api/approvalApi';
import { getUsers } from '../../api/userApi';
import { HiOutlinePlus, HiOutlineTrash, HiOutlinePencil } from 'react-icons/hi';
import toast, { Toaster } from 'react-hot-toast';

export default function ApprovalRules() {
  const [rules, setRules] = useState([]);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editRule, setEditRule] = useState(null);
  const [form, setForm] = useState({ name: '', approval_type: 'sequential', approval_percentage: 50, approvers: [] });
  const [saving, setSaving] = useState(false);

  useEffect(() => { loadData(); }, []);

  const loadData = async () => {
    try {
      const [rulesRes, usersRes] = await Promise.all([getApprovalRules(), getUsers()]);
      setRules(rulesRes.data);
      setUsers(usersRes.data.filter((u) => u.role === 'manager' || u.role === 'admin'));
    } catch { toast.error('Failed to load data'); }
    finally { setLoading(false); }
  };

  const openCreate = () => {
    setEditRule(null);
    setForm({ name: '', approval_type: 'sequential', approval_percentage: 50, approvers: [] });
    setShowModal(true);
  };

  const openEdit = (rule) => {
    setEditRule(rule);
    setForm({
      name: rule.name,
      approval_type: rule.approval_type,
      approval_percentage: rule.approval_percentage || 50,
      approvers: rule.approvers.map((a) => ({
        approver_id: a.approver_id, step_order: a.step_order, is_required: a.is_required
      }))
    });
    setShowModal(true);
  };

  const addApprover = () => {
    if (users.length === 0) return;
    setForm({
      ...form,
      approvers: [...form.approvers, { approver_id: users[0].id, step_order: form.approvers.length, is_required: true }]
    });
  };

  const removeApprover = (i) => {
    setForm({ ...form, approvers: form.approvers.filter((_, idx) => idx !== i) });
  };

  const updateApprover = (i, field, value) => {
    const updated = [...form.approvers];
    updated[i] = { ...updated[i], [field]: value };
    setForm({ ...form, approvers: updated });
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (form.approvers.length === 0) { toast.error('Add at least one approver'); return; }
    setSaving(true);
    try {
      const payload = {
        ...form,
        approval_percentage: form.approval_type === 'percentage' ? form.approval_percentage : null
      };
      if (editRule) {
        await updateApprovalRule(editRule.id, payload);
        toast.success('Rule updated');
      } else {
        await createApprovalRule(payload);
        toast.success('Rule created');
      }
      setShowModal(false);
      loadData();
    } catch (err) { toast.error(err.response?.data?.detail || 'Save failed'); }
    finally { setSaving(false); }
  };

  const handleDelete = async (ruleId) => {
    if (!window.confirm('Delete this approval rule?')) return;
    try {
      await deleteApprovalRule(ruleId);
      toast.success('Rule deleted');
      loadData();
    } catch { toast.error('Failed to delete'); }
  };

  const handleToggleActive = async (rule) => {
    try {
      await updateApprovalRule(rule.id, { is_active: !rule.is_active });
      toast.success(rule.is_active ? 'Rule deactivated' : 'Rule activated');
      loadData();
    } catch { toast.error('Failed to update'); }
  };

  return (
    <>
      <Toaster position="top-right" />
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2>Approval Rules</h2>
          <p>Configure how expenses are approved in your company</p>
        </div>
        <button className="btn btn-primary" onClick={openCreate}>
          <HiOutlinePlus /> New Rule
        </button>
      </div>

      <div className="page-body fade-in">
        {loading ? <p>Loading...</p> : rules.length === 0 ? (
          <div className="card">
            <div className="card-body empty-state">
              <div className="icon">⚙️</div>
              <h4>No rules configured</h4>
              <p>Expenses will be auto-approved until a rule is created</p>
            </div>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {rules.map((rule) => (
              <div className="card" key={rule.id}>
                <div className="card-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <h3>{rule.name}</h3>
                    <span className={`badge ${rule.is_active ? 'approved' : 'rejected'}`}>
                      <span className="badge-dot" />{rule.is_active ? 'Active' : 'Inactive'}
                    </span>
                    <span className="badge submitted">{rule.approval_type}</span>
                    {rule.approval_type === 'percentage' && (
                      <span className="badge pending">{rule.approval_percentage}% threshold</span>
                    )}
                  </div>
                  <div className="action-btns">
                    <button className="btn btn-sm btn-secondary" onClick={() => handleToggleActive(rule)}>
                      {rule.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(rule)}><HiOutlinePencil /></button>
                    <button className="btn btn-sm btn-danger" onClick={() => handleDelete(rule.id)}><HiOutlineTrash /></button>
                  </div>
                </div>
                <div className="card-body">
                  <div className="approver-list">
                    {rule.approvers.map((a, i) => (
                      <div className="approver-item" key={a.id}>
                        <span className="order">#{a.step_order + 1}</span>
                        <span className="name">{a.approver_name} ({a.approver_email})</span>
                        <span className="required-toggle">
                          {a.is_required ? '🔴 Required' : '🟢 Optional'}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" style={{ maxWidth: '600px' }} onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>{editRule ? 'Edit Rule' : 'Create Approval Rule'}</h3>
            </div>
            <div className="modal-body">
              <form onSubmit={handleSave}>
                <div className="form-group">
                  <label>Rule Name</label>
                  <input className="form-control" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required placeholder="Standard Approval" />
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Approval Type</label>
                    <select className="form-control" value={form.approval_type} onChange={(e) => setForm({ ...form, approval_type: e.target.value })}>
                      <option value="sequential">Sequential</option>
                      <option value="parallel">Parallel</option>
                      <option value="percentage">Percentage Based</option>
                    </select>
                  </div>
                  {form.approval_type === 'percentage' && (
                    <div className="form-group">
                      <label>Approval Percentage</label>
                      <input className="form-control" type="number" min="1" max="100" value={form.approval_percentage}
                        onChange={(e) => setForm({ ...form, approval_percentage: parseInt(e.target.value) })} />
                    </div>
                  )}
                </div>

                <div style={{ marginBottom: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                    <label style={{ fontSize: '0.8rem', fontWeight: 500, color: 'var(--text-secondary)' }}>Approvers</label>
                    <button type="button" className="btn btn-sm btn-secondary" onClick={addApprover}>
                      <HiOutlinePlus /> Add
                    </button>
                  </div>
                  <div className="approver-list">
                    {form.approvers.map((a, i) => (
                      <div className="approver-item" key={i}>
                        <span className="order">#{i + 1}</span>
                        <select className="form-control" style={{ flex: 1, padding: '6px 28px 6px 8px' }} value={a.approver_id}
                          onChange={(e) => updateApprover(i, 'approver_id', e.target.value)}>
                          {users.map((u) => <option key={u.id} value={u.id}>{u.name} ({u.email})</option>)}
                        </select>
                        <label className="required-toggle">
                          <input type="checkbox" checked={a.is_required} onChange={(e) => updateApprover(i, 'is_required', e.target.checked)} />
                          Required
                        </label>
                        <button type="button" className="btn btn-sm btn-icon btn-danger" onClick={() => removeApprover(i)}>
                          <HiOutlineTrash />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>

                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                  <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                  <button type="submit" className="btn btn-primary" disabled={saving}>
                    {saving ? 'Saving...' : (editRule ? 'Update Rule' : 'Create Rule')}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
