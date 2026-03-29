import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import toast, { Toaster } from 'react-hot-toast';
import { HiOutlineCurrencyRupee } from 'react-icons/hi';

export default function SignUp() {
  const { register } = useAuth();
  const [form, setForm] = useState({
    company_name: '',
    admin_name: '',
    email: '',
    password: '',
    confirm_password: '',
    base_currency: 'INR',
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (form.password !== form.confirm_password) {
      toast.error('Passwords do not match');
      return;
    }

    setLoading(true);
    try {
      await register(form);
      toast.success('Company registered!');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  return (
    <div className="auth-page">
      <Toaster position="top-right" />
      <div className="auth-container">
        <div className="auth-card">
          <div className="auth-logo">
<<<<<<< HEAD
            <div className="logo-icon"><HiOutlineCurrencyRupee /></div>
            <h2>Create Your Company</h2>
            <p>Set up your reimbursement workspace</p>
=======
            <div className="logo-icon">RZ</div>
            <h2>Create Your Reimburze Workspace</h2>
            <p>Set up your company with the Odoo palette</p>
>>>>>>> 92f327561f3d5898a40c4fa277f5c9a426db665b
          </div >

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Company Name</label>
              <input className="form-control" value={form.company_name} onChange={set('company_name')} required placeholder="Acme Corp" />
            </div>
            <div className="form-group">
              <label>Admin Name</label>
              <input className="form-control" value={form.admin_name} onChange={set('admin_name')} required placeholder="John Smith" />
            </div>
            <div className="form-group">
              <label>Email</label>
              <input className="form-control" type="email" value={form.email} onChange={set('email')} required placeholder="admin@acme.com" />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Password</label>
                <input className="form-control" type="password" value={form.password} onChange={set('password')} required placeholder="Password" />
              </div>
              <div className="form-group">
                <label>Confirm Password</label>
                <input className="form-control" type="password" value={form.confirm_password} onChange={set('confirm_password')} required placeholder="Confirm password" />
              </div>
            </div>
            <div className="form-group">
              <label>Base Currency</label>
              <select className="form-control" value={form.base_currency} onChange={set('base_currency')}>
                <option value="INR">INR - Indian Rupee</option>
                <option value="USD">USD - US Dollar</option>
                <option value="EUR">EUR - Euro</option>
                <option value="GBP">GBP - British Pound</option>
                <option value="JPY">JPY - Japanese Yen</option>
                <option value="AUD">AUD - Australian Dollar</option>
                <option value="CAD">CAD - Canadian Dollar</option>
              </select>
            </div>
            <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
              {loading ? 'Creating...' : 'Create Company'}
            </button>
          </form>

          <div className="auth-footer">
            Already have an account? <Link to="/signin">Sign In</Link>
          </div>
        </div >
      </div >
    </div >
  );
}
