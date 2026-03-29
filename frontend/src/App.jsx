import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import MainLayout from './components/Layout/MainLayout';

// Auth
import SignUp from './pages/Auth/SignUp';
import SignIn from './pages/Auth/SignIn';
import ForgotPassword from './pages/Auth/ForgotPassword';
import SetupAccount from './pages/Auth/SetupAccount';
import VerifyOTP from './pages/Auth/VerifyOTP';

// Employee
import Dashboard from './pages/Employee/Dashboard';
import ExpenseForm from './pages/Employee/ExpenseForm';

// Manager
import ApprovalQueue from './pages/Manager/ApprovalQueue';

// Admin
import AdminDashboard from './pages/Admin/AdminDashboard';
import UserManagement from './pages/Admin/UserManagement';
import ApprovalRules from './pages/Admin/ApprovalRules';
import ExpenseOversight from './pages/Admin/ExpenseOversight';
import AuditTrail from './pages/Admin/AuditTrail';
import SystemMonitor from './pages/Admin/SystemMonitor';

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public Routes */}
          <Route path="/signup" element={<SignUp />} />
          <Route path="/signin" element={<SignIn />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/setup-account" element={<SetupAccount />} />
          <Route path="/verify-otp" element={<VerifyOTP />} />

          {/* Protected Routes */}
          <Route element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>

            {/* Employee routes */}
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/expenses/new" element={<ExpenseForm />} />
            <Route path="/expenses/:id" element={<ExpenseForm />} />

            {/* Manager routes */}
            <Route path="/approvals" element={
              <ProtectedRoute roles={['manager', 'admin']}><ApprovalQueue /></ProtectedRoute>
            } />

            {/* Admin routes */}
            <Route path="/admin/dashboard" element={
              <ProtectedRoute roles={['admin']}><AdminDashboard /></ProtectedRoute>
            } />
            <Route path="/admin/users" element={
              <ProtectedRoute roles={['admin']}><UserManagement /></ProtectedRoute>
            } />
            <Route path="/admin/rules" element={
              <ProtectedRoute roles={['admin']}><ApprovalRules /></ProtectedRoute>
            } />
            <Route path="/admin/expenses" element={
              <ProtectedRoute roles={['admin']}><ExpenseOversight /></ProtectedRoute>
            } />
            <Route path="/admin/audit" element={
              <ProtectedRoute roles={['admin']}><AuditTrail /></ProtectedRoute>
            } />
            <Route path="/admin/system" element={
              <ProtectedRoute roles={['admin']}><SystemMonitor /></ProtectedRoute>
            } />
          </Route>

          {/* Default redirect */}
          <Route path="*" element={<Navigate to="/signin" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
