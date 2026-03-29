import api from './axiosInstance';

export const getExpenses = (status) => api.get('/expenses', { params: status ? { status } : {} });
export const getExpense = (id) => api.get(`/expenses/${id}`);
export const getExpenseSummary = () => api.get('/expenses/summary');
export const createExpense = (data) => api.post('/expenses', data);
export const updateExpense = (id, data) => api.put(`/expenses/${id}`, data);
export const submitExpense = (id) => api.post(`/expenses/${id}/submit`);
export const uploadReceipt = (id, file) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post(`/expenses/${id}/receipt`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
};
