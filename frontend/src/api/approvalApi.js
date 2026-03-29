import api from './axiosInstance';

export const getPendingApprovals = () => api.get('/approvals');
export const approveStep = (stepId, data) => api.post(`/approvals/${stepId}/approve`, data);
export const rejectStep = (stepId, data) => api.post(`/approvals/${stepId}/reject`, data);

export const getApprovalRules = () => api.get('/admin/approval-rules');
export const createApprovalRule = (data) => api.post('/admin/approval-rules', data);
export const updateApprovalRule = (id, data) => api.put(`/admin/approval-rules/${id}`, data);
export const deleteApprovalRule = (id) => api.delete(`/admin/approval-rules/${id}`);
