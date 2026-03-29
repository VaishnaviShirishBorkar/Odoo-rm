import api from './axiosInstance';

export const parseReceipt = (file) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post('/ocr/parse-receipt', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
};

export const getCurrencies = () => api.get('/currencies');
export const convertCurrency = (amount, from, to) =>
  api.get('/currencies/convert', { params: { amount, from_currency: from, to_currency: to } });
