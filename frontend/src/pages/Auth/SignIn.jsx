import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import toast, { Toaster } from 'react-hot-toast';
import { HiOutlineCurrencyRupee } from 'react-icons/hi';

export default function SignIn() {
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(email, password);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <Toaster position="top-right" />
      <div className="auth-container">
        <div className="auth-card">
          <div className="auth-logo">
<<<<<<< HEAD
            <div className="logo-icon"><HiOutlineCurrencyRupee /></div>
            <h2>Welcome Back</h2>
            <p>Sign in to your reimbursement account</p>
=======
            <div className="logo-icon">RZ</div>
            <h2>Welcome to Reimburze</h2>
            <p>Sign in to your Odoo-colored reimbursement workspace</p>
>>>>>>> 92f327561f3d5898a40c4fa277f5c9a426db665b
          </div >

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Email</label>
              <input className="form-control" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required placeholder="you@company.com" />
            </div>
            <div className="form-group">
              <label>Password</label>
              <input className="form-control" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required placeholder="Password" />
            </div>
            <div style={{ textAlign: 'right', marginBottom: '16px' }}>
              <Link to="/forgot-password" style={{ fontSize: '0.82rem' }}>Forgot Password?</Link>
            </div>
            <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <div className="auth-footer">
            New company? <Link to="/signup">Create a Reimburze workspace</Link>
          </div>
        </div >
      </div >
    </div >
  );
}
