import { createContext, useContext, useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { signin as signinApi, signup as signupApi, getMe } from '../api/authApi';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const saved = localStorage.getItem('user');
    if (token && saved) {
      try {
        setUser(JSON.parse(saved));
      } catch {
        localStorage.clear();
      }
    }
    setLoading(false);
  }, []);

  const login = async (email, password) => {
    const res = await signinApi({ email, password });
    const data = res.data;

    if (data.requires_otp) {
      navigate('/verify-otp', {
        state: { email, sessionToken: data.session_token }
      });
      return;
    }

    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    localStorage.setItem('user', JSON.stringify(data.user));
    setUser(data.user);
    redirectByRole(data.user.role);
  };

  const register = async (formData) => {
    const res = await signupApi(formData);
    const data = res.data;
    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    localStorage.setItem('user', JSON.stringify(data.user));
    setUser(data.user);
    redirectByRole(data.user.role);
  };

  const logout = () => {
    localStorage.clear();
    setUser(null);
    navigate('/signin');
  };

  const redirectByRole = (role) => {
    switch (role) {
      case 'admin': navigate('/admin/dashboard'); break;
      case 'manager': navigate('/approvals'); break;
      default: navigate('/dashboard'); break;
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
