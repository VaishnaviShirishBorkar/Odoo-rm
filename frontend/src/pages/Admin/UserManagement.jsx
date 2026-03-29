import { useState, useEffect } from "react";
import {
  getUsers,
  createUser,
  updateUser,
  deleteUser,
  resendPassword,
} from "../../api/userApi";
import { HiOutlinePlus, HiOutlineKey, HiOutlineTrash } from "react-icons/hi";
import toast, { Toaster } from "react-hot-toast";

export default function UserManagement() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ name: "", email: "", role: "employee" });
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    try {
      const res = await getUsers();
      setUsers(res.data);
    } catch {
      toast.error("Failed to load users");
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setCreating(true);
    try {
      const res = await createUser(form);
      if (res.data.email_sent) {
        toast.success(res.data.message || "User created and password emailed", {
          duration: 10000,
        });
      } else {
        toast.error(
          `${res.data.message || "User created, but email failed"}${res.data.generated_password ? `. Temp password: ${res.data.generated_password}` : ""}`,
          { duration: 12000 }
        );
      }
      setShowModal(false);
      setForm({ name: "", email: "", role: "employee" });
      loadUsers();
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
        toast.success(res.data.message || "New password emailed", {
          duration: 10000,
        });
      } else {
        toast.error(
          `${res.data.message || "Email failed"}${res.data.generated_password ? `. Temp password: ${res.data.generated_password}` : ""}`,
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
      loadUsers();
    } catch {
      toast.error("Failed to deactivate user");
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    try {
      await updateUser(userId, { role: newRole });
      toast.success("Role updated");
      loadUsers();
    } catch {
      toast.error("Failed to update role");
    }
  };

  return (
    <>
      <Toaster position="top-right" />
      <div
        className="page-header"
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div>
          <h2>User Management</h2>
          <p>Manage company users and their roles</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowModal(true)}>
          <HiOutlinePlus /> Add User
        </button>
      </div>

      <div className="page-body fade-in">
        <div className="card">
          <div className="card-body table-container">
            {loading ? (
              <p style={{ padding: "20px", color: "var(--text-muted)" }}>
                Loading...
              </p>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td
                        style={{
                          color: "var(--text-primary)",
                          fontWeight: 500,
                        }}
                      >
                        {u.name}
                      </td>
                      <td>{u.email}</td>
                      <td>
                        <select
                          className="form-control"
                          style={{
                            width: "auto",
                            padding: "4px 28px 4px 8px",
                            fontSize: "0.78rem",
                          }}
                          value={u.role}
                          onChange={(e) =>
                            handleRoleChange(u.id, e.target.value)
                          }
                        >
                          <option value="admin">Admin</option>
                          <option value="manager">Manager</option>
                          <option value="employee">Employee</option>
                        </select>
                      </td>
                      <td>
                        <span
                          className={`badge ${u.is_active ? "approved" : "rejected"}`}
                        >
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
                          <button
                            className="btn btn-sm btn-danger"
                            onClick={() => handleDelete(u.id)}
                            title="Deactivate"
                          >
                            <HiOutlineTrash />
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

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Add New User</h3>
            </div>
            <div className="modal-body">
              <form onSubmit={handleCreate}>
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
                    onChange={(e) =>
                      setForm({ ...form, email: e.target.value })
                    }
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
                <div
                  className="modal-footer"
                  style={{ padding: 0, border: "none", marginTop: "16px" }}
                >
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => setShowModal(false)}
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={creating}
                  >
                    {creating ? "Creating..." : "Create User"}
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
