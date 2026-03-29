import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import MainLayout from './components/Layout/MainLayout';
import SignUp from './pages/Auth/SignUp';
import SignIn from './pages/Auth/SignIn';
import ForgotPassword from './pages/Auth/ForgotPassword';
import Dashboard from './pages/Employee/Dashboard';
import ExpenseForm from './pages/Employee/ExpenseForm';
import ApprovalQueue from './pages/Manager/ApprovalQueue';
import UserManagement from './pages/Admin/UserManagement';
import ApprovalRules from './pages/Admin/ApprovalRules';

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public Routes */}
          <Route path="/signup" element={<SignUp />} />
          <Route path="/signin" element={<SignIn />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />

          {/* Protected Routes */}
          <Route element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/expenses/new" element={<ExpenseForm />} />
            <Route path="/expenses/:id" element={<ExpenseForm />} />
            <Route path="/approvals" element={
              <ProtectedRoute roles={['manager', 'admin']}><ApprovalQueue /></ProtectedRoute>
            } />
            <Route path="/admin/users" element={
              <ProtectedRoute roles={['admin']}><UserManagement /></ProtectedRoute>
            } />
            <Route path="/admin/rules" element={
              <ProtectedRoute roles={['admin']}><ApprovalRules /></ProtectedRoute>
            } />
          </Route>

          {/* Default redirect */}
          <Route path="*" element={<Navigate to="/signin" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
