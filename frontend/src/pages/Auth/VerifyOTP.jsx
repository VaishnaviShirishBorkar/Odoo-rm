import { useState, useEffect, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { verifyOtp } from '../../api/authApi';
import toast, { Toaster } from 'react-hot-toast';
import { HiOutlineShieldCheck } from 'react-icons/hi';

export default function VerifyOTP() {
  const location = useLocation();
  const navigate = useNavigate();
  const { email, sessionToken } = location.state || {};

  const [otp, setOtp] = useState(['', '', '', '', '', '']);
  const [loading, setLoading] = useState(false);
  const [timeLeft, setTimeLeft] = useState(300);
  const inputRefs = useRef([]);

  useEffect(() => {
    if (!email || !sessionToken) {
      navigate('/signin', { replace: true });
      return;
    }
    inputRefs.current[0]?.focus();
  }, [email, sessionToken, navigate]);

  useEffect(() => {
    if (timeLeft <= 0) return;
    const timer = setInterval(() => setTimeLeft((t) => t - 1), 1000);
    return () => clearInterval(timer);
  }, [timeLeft]);

  const handleChange = (index, value) => {
    if (!/^\d*$/.test(value)) return;
    const newOtp = [...otp];
    newOtp[index] = value.slice(-1);
    setOtp(newOtp);
    if (value && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  };

  const handleKeyDown = (index, e) => {
    if (e.key === 'Backspace' && !otp[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  };

  const handlePaste = (e) => {
    e.preventDefault();
    const pasted = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6);
    if (pasted.length === 6) {
      setOtp(pasted.split(''));
      inputRefs.current[5]?.focus();
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const code = otp.join('');
    if (code.length !== 6) {
      toast.error('Please enter the full 6-digit code');
      return;
    }
    setLoading(true);
    try {
      const res = await verifyOtp({ email, otp: code, session_token: sessionToken });
      const data = res.data;
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('refresh_token', data.refresh_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      toast.success('Verified successfully');
      navigate('/admin/dashboard', { replace: true });
      window.location.reload();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Verification failed');
      setOtp(['', '', '', '', '', '']);
      inputRefs.current[0]?.focus();
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

  if (!email || !sessionToken) return null;

  return (
    <div className="auth-page">
      <Toaster position="top-right" />
      <div className="auth-container">
        <div className="auth-card">
          <div className="auth-logo">
            <div className="logo-icon" style={{ fontSize: '1.5rem' }}><HiOutlineShieldCheck /></div>
            <h2>Verify Your Identity</h2>
            <p>Enter the 6-digit code sent to <strong>{email}</strong></p>
          </div>

          <form onSubmit={handleSubmit}>
            <div style={{
              display: 'flex', gap: '8px', justifyContent: 'center',
              margin: '24px 0'
            }}>
              {otp.map((digit, i) => (
                <input
                  key={i}
                  ref={(el) => (inputRefs.current[i] = el)}
                  type="text"
                  inputMode="numeric"
                  maxLength={1}
                  value={digit}
                  onChange={(e) => handleChange(i, e.target.value)}
                  onKeyDown={(e) => handleKeyDown(i, e)}
                  onPaste={i === 0 ? handlePaste : undefined}
                  style={{
                    width: '48px', height: '56px',
                    textAlign: 'center', fontSize: '1.4rem', fontWeight: 600,
                    border: '2px solid var(--border)',
                    borderRadius: '8px',
                    background: 'var(--bg-secondary)',
                    color: 'var(--text-primary)',
                    outline: 'none',
                    transition: 'border-color 0.2s',
                  }}
                  onFocus={(e) => (e.target.style.borderColor = 'var(--primary)')}
                  onBlur={(e) => (e.target.style.borderColor = 'var(--border)')}
                />
              ))}
            </div>

            <div style={{ textAlign: 'center', marginBottom: '16px', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              {timeLeft > 0
                ? <>Code expires in <strong>{formatTime(timeLeft)}</strong></>
                : <span style={{ color: 'var(--danger)' }}>Code expired. Please sign in again.</span>
              }
            </div>

            <button
              className="btn btn-primary"
              style={{ width: '100%', justifyContent: 'center' }}
              disabled={loading || timeLeft <= 0}
            >
              {loading ? 'Verifying...' : 'Verify'}
            </button>
          </form>

          <div className="auth-footer">
            <button
              onClick={() => navigate('/signin', { replace: true })}
              style={{
                background: 'none', border: 'none', color: 'var(--primary)',
                cursor: 'pointer', fontSize: '0.85rem'
              }}
            >
              Back to Sign In
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
