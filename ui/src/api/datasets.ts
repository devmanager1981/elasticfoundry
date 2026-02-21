import apiClient from './client';

export const uploadDataset = async (formData: FormData) => {
  const response = await apiClient.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const detectSchema = async (data: any[]) => {
  const response = await apiClient.post('/detect-schema', { data });
  return response.data;
};
