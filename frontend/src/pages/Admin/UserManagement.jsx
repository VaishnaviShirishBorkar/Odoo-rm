import { useState, useEffect } from "react";
import {
  getUsers,
  createUser,
  updateUser,
  deleteUser,
  resendPassword,
} from "../../api/userApi";
import { getEmployeeSummary } from "../../api/adminApi";
import { HiOutlinePlus, HiOutlineKey, HiOutlineTrash, HiOutlineCheckCircle } from "react-icons/hi";
import toast, { Toaster } from "react-hot-toast";

const fmt = (n) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(n || 0);

export default function UserManagement() {
  const [users, setUsers] = useState([]);
  const [summaryMap, setSummaryMap] = useState({});
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ name: "", email: "", role: "employee", manager_id: "" });
  const [creating, setCreating] = useState(false);
  const [search, setSearch] = useState("");

  const hasRootUser = users.some((u) => !u.manager_id);
  const managerOptions = users.filter((u) => u.is_active);
  const managerRequired = hasRootUser;

  useEffect(() => {
    loadAll();
  }, []);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [usersRes, summaryRes] = await Promise.all([
        getUsers(),
        getEmployeeSummary(),
      ]);
      setUsers(usersRes.data);
      // Build map: user_id → spending data
      const map = {};
      (summaryRes.data || []).forEach((s) => {
        map[s.user_id] = s;
      });
      setSummaryMap(map);
    } catch {
      toast.error("Failed to load users");
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    if (managerRequired && !form.manager_id) {
      toast.error("Please assign a reporting manager");
      return;
    }

    setCreating(true);
    try {
      const payload = {
        ...form,
        manager_id: form.manager_id || null,
      };
      const res = await createUser(payload);
      if (res.data.email_sent) {
        toast.success(res.data.message || "User created and password emailed", { duration: 10000 });
      } else {
        toast.error(
          `${res.data.message || "User created, but email failed"}${
            res.data.generated_password ? `. Temp password: ${res.data.generated_password}` : ""
          }`,
          { duration: 12000 }
        );
      }
      setShowModal(false);
      setForm({ name: "", email: "", role: "employee", manager_id: "" });
      loadAll();
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to create user");
    } finally {
      setCreating(false);
    }
  };

  const handleResend = async (userId) => {
    try {
      const res = await resendPassword(userId);
      if (res.data.email_sent) {
        toast.success(res.data.message || "New password emailed", { duration: 10000 });
      } else {
        toast.error(
          `${res.data.message || "Email failed"}${
            res.data.generated_password ? `. Temp password: ${res.data.generated_password}` : ""
          }`,
          { duration: 12000 }
        );
      }
    } catch {
      toast.error("Failed to resend password");
    }
  };

  const handleDelete = async (userId) => {
    if (!window.confirm("Deactivate this user?")) return;
    try {
      await deleteUser(userId);
      toast.success("User deactivated");
      loadAll();
    } catch {
      toast.error("Failed to deactivate user");
    }
  };

  const handleRestore = async (userId, name, role) => {
    try {
      await updateUser(userId, { name, role, is_active: true });
      toast.success("User restored");
      loadAll();
    } catch {
      toast.error("Failed to restore user");
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    try {
      await updateUser(userId, { role: newRole });
      toast.success("Role updated");
      loadAll();
    } catch {
      toast.error("Failed to update role");
    }
  };

  const filtered = users.filter(
    (u) =>
      u.name.toLowerCase().includes(search.toLowerCase()) ||
      u.email.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <>
      <Toaster position="top-right" />

      <div
        className="page-header"
        style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
      >
        <div>
          <h2>User Management</h2>
          <p>Manage company users, roles and spending visibility</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowModal(true)}>
          <HiOutlinePlus /> Add User
        </button>
      </div>

      <div className="page-body fade-in">
        {/* Search */}
        <div style={{ marginBottom: 16 }}>
          <input
            className="form-control"
            style={{ maxWidth: 320 }}
            placeholder="Search by name or email…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="card">
          <div className="card-header">
            <h3>All Users</h3>
            <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
              {filtered.length} user{filtered.length !== 1 ? "s" : ""}
            </span>
          </div>
          <div className="card-body table-container" style={{ padding: 0 }}>
            {loading ? (
              <p style={{ padding: "24px", color: "var(--text-muted)", textAlign: "center" }}>Loading…</p>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Reports To</th>
                    <th>Approved (INR)</th>
                    <th>Pending</th>
                    <th>Expenses</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filtered.map((u) => {
                    const summary = summaryMap[u.id] || {};
                    return (
                      <tr key={u.id}>
                        <td style={{ color: "var(--text-primary)", fontWeight: 500 }}>{u.name}</td>
                        <td>{u.email}</td>
                        <td>
                          <select
                            className="form-control"
                            style={{ width: "auto", padding: "4px 28px 4px 8px", fontSize: "0.78rem" }}
                            value={u.role}
                            onChange={(e) => handleRoleChange(u.id, e.target.value)}
                          >
                            <option value="admin">Admin</option>
                            <option value="manager">Manager</option>
                            <option value="employee">Employee</option>
                          </select>
                        </td>
                        <td style={{ color: "var(--text-secondary)" }}>
                          {u.manager_name || "Root user"}
                        </td>
                        <td style={{ fontWeight: 600, color: "var(--success)" }}>
                          {fmt(summary.approved_total)}
                        </td>
                        <td style={{ color: "var(--warning)" }}>
                          {fmt(summary.pending_total)}
                        </td>
                        <td style={{ color: "var(--text-secondary)" }}>
                          {summary.total_expenses ?? 0}
                        </td>
                        <td>
                          <span className={`badge ${u.is_active ? "approved" : "rejected"}`}>
                            <span className="badge-dot" />
                            {u.is_active ? "Active" : "Inactive"}
                          </span>
                        </td>
                        <td>
                          <div className="action-btns">
                            <button
                              className="btn btn-sm btn-secondary"
                              onClick={() => handleResend(u.id)}
                              title="Resend Password"
                            >
                              <HiOutlineKey />
                            </button>
                            {u.is_active ? (
                              <button
                                className="btn btn-sm btn-danger"
                                onClick={() => handleDelete(u.id)}
                                title="Deactivate"
                              >
                                <HiOutlineTrash />
                              </button>
                            ) : (
                              <button
                                className="btn btn-sm btn-success"
                                onClick={() => handleRestore(u.id, u.name, u.role)}
                                title="Restore User"
                              >
                                <HiOutlineCheckCircle />
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Add New User</h3>
              <button className="btn btn-sm btn-secondary" onClick={() => setShowModal(false)}>✕</button>
            </div>
            <div className="modal-body">
              <form onSubmit={handleCreate}>
                <p style={{ marginTop: 0, marginBottom: 16, color: "var(--text-muted)", fontSize: "0.9rem" }}>
                  {managerRequired
                    ? "Every new user must be assigned to a reporting manager."
                    : "No root user exists yet, so you can leave reporting manager blank for the first top-level user."}
                </p>
                <div className="form-group">
                  <label>Full Name</label>
                  <input
                    className="form-control"
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    required
                    placeholder="John Smith"
                  />
                </div>
                <div className="form-group">
                  <label>Email</label>
                  <input
                    className="form-control"
                    type="email"
                    value={form.email}
                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                    required
                    placeholder="john@company.com"
                  />
                </div>
                <div className="form-group">
                  <label>Role</label>
                  <select
                    className="form-control"
                    value={form.role}
                    onChange={(e) => setForm({ ...form, role: e.target.value })}
                  >
                    <option value="employee">Employee</option>
                    <option value="manager">Manager</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Reporting Manager</label>
                  <select
                    className="form-control"
                    value={form.manager_id}
                    onChange={(e) => setForm({ ...form, manager_id: e.target.value })}
                    required={managerRequired}
                  >
                    <option value="">
                      {managerRequired ? "Select reporting manager" : "No manager (root user)"}
                    </option>
                    {managerOptions.map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.name} ({u.role})
                      </option>
                    ))}
                  </select>
                </div>
                <div className="modal-footer" style={{ padding: 0, border: "none", marginTop: 16 }}>
                  <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                    Cancel
                  </button>
                  <button type="submit" className="btn btn-primary" disabled={creating}>
                    {creating ? "Creating…" : "Create User"}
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
