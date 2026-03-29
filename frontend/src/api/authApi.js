import api from './axiosInstance';

export const signup = (data) => api.post('/auth/signup', data);
export const signin = (data) => api.post('/auth/signin', data);
export const verifyOtp = (data) => api.post('/auth/verify-otp', data);
export const setupAccount = (data) => api.post('/auth/setup-account', data);
export const forgotPassword = (data) => api.post('/auth/forgot-password', data);
export const changePassword = (data) => api.put('/auth/change-password', data);
export const getMe = () => api.get('/auth/me');
