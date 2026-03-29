import { useState } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { setupAccount } from '../../api/authApi';
import toast, { Toaster } from 'react-hot-toast';
import { HiOutlineLockClosed } from 'react-icons/hi';

export default function SetupAccount() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get('token');

  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(false);

  const validate = () => {
    if (password !== confirmPassword) {
      toast.error('Passwords do not match');
      return false;
    }
    if (password.length < 8) {
      toast.error('Password must be at least 8 characters');
      return false;
    }
    if (!/[A-Z]/.test(password)) {
      toast.error('Password must contain at least 1 uppercase letter');
      return false;
    }
    if (!/\d/.test(password)) {
      toast.error('Password must contain at least 1 digit');
      return false;
    }
    return true;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;
    setLoading(true);
    try {
      await setupAccount({ token, password, confirm_password: confirmPassword });
      setDone(true);
      toast.success('Account set up successfully!');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Setup failed');
    } finally {
      setLoading(false);
    }
  };

  if (!token) {
    return (
      <div className="auth-page">
        <div className="auth-container">
          <div className="auth-card">
            <div className="auth-logo">
              <div className="logo-icon" style={{ fontSize: '1.5rem' }}><HiOutlineLockClosed /></div>
              <h2>Invalid Link</h2>
              <p>This invite link is invalid or missing a token.</p>
            </div>
            <div className="auth-footer">
              <Link to="/signin">Go to Sign In</Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-page">
      <Toaster position="top-right" />
      <div className="auth-container">
        <div className="auth-card">
          <div className="auth-logo">
            <div className="logo-icon" style={{ fontSize: '1.5rem' }}><HiOutlineLockClosed /></div>
            <h2>Set Your Password</h2>
            <p>Create a secure password for your account</p>
          </div>

          {done ? (
            <div style={{ textAlign: 'center', padding: '20px 0' }}>
              <p style={{ color: 'var(--success)', marginBottom: '12px' }}>Your account is ready.</p>
              <Link to="/signin" className="btn btn-primary" style={{ display: 'inline-flex' }}>Sign In Now</Link>
            </div>
          ) : (
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Password</label>
                <input
                  className="form-control"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  placeholder="Min 8 chars, 1 uppercase, 1 digit"
                />
              </div>
              <div className="form-group">
                <label>Confirm Password</label>
                <input
                  className="form-control"
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                  placeholder="Re-enter your password"
                />
              </div>
              <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
                {loading ? 'Setting up...' : 'Set Password'}
              </button>
            </form>
          )}

          <div className="auth-footer">
            Already have an account? <Link to="/signin">Sign In</Link>
          </div>
        </div>
      </div>
    </div>
  );
}
