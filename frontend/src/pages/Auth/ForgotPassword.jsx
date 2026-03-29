import { useState } from 'react';
import { Link } from 'react-router-dom';
import { forgotPassword } from '../../api/authApi';
import toast, { Toaster } from 'react-hot-toast';
import { HiOutlineKey } from 'react-icons/hi';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await forgotPassword({ email });
      setSent(true);
      toast.success(res.data.message);
      if (res.data.temp_password) {
        toast.success(`Temp password: ${res.data.temp_password}`, { duration: 10000 });
      }
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Request failed');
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
            <div className="logo-icon"><HiOutlineKey /></div>
=======
            <div className="logo-icon">RZ</div>
>>>>>>> 92f327561f3d5898a40c4fa277f5c9a426db665b
            <h2>Reset Password</h2>
            <p>Enter your email to receive a new password</p>
          </div>

          {sent ? (
            <div style={{ textAlign: 'center', padding: '20px 0' }}>
              <p style={{ color: 'var(--success)', marginBottom: '12px' }}>New password sent to your email</p>
              <Link to="/signin" className="btn btn-primary" style={{ display: 'inline-flex' }}>Back to Sign In</Link>
            </div>
          ) : (
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Email Address</label>
                <input className="form-control" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required placeholder="you@company.com" />
              </div>
              <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
                {loading ? 'Sending...' : 'Send New Password'}
              </button>
            </form>
          )}

          <div className="auth-footer">
            Remember your password? <Link to="/signin">Sign In</Link>
          </div>
        </div>
      </div>
    </div>
  );
}
