import api from './axiosInstance';

// ── Analytics ──────────────────────────────────────
export const getAdminOverview = () => api.get('/admin/analytics/overview');
export const getMonthlyTrend = (months = 12) => api.get(`/admin/analytics/monthly-trend?months=${months}`);
export const getCategoryBreakdown = () => api.get('/admin/analytics/category-breakdown');
export const getTopSpenders = (limit = 10) => api.get(`/admin/analytics/top-spenders?limit=${limit}`);
export const getEmployeeSummary = () => api.get('/admin/analytics/employee-summary');

// ── Expenses Oversight ─────────────────────────────
export const getAdminExpenses = (params = {}) => {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') query.append(k, v); });
  return api.get(`/admin/expenses?${query.toString()}`);
};

// ── Audit Trail ────────────────────────────────────
export const getAuditTrail = (params = {}) => {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') query.append(k, v); });
  return api.get(`/admin/audit-trail?${query.toString()}`);
};

// ── System Health ──────────────────────────────────
export const getSystemHealth = () => api.get('/admin/system-health');

// ── Categories helper ──────────────────────────────
export const getAdminCategories = () => api.get('/admin/categories');
