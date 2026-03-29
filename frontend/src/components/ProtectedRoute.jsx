import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ children, roles }) {
  const { user, loading } = useAuth();

  if (loading) return <div className="auth-page"><div className="auth-container"><p>Loading...</p></div></div>;

  if (!user) return <Navigate to="/signin" replace />;

  if (roles && !roles.includes(user.role)) return <Navigate to="/dashboard" replace />;

  return children;
}
