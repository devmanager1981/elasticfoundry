import apiClient from './client';

export const createWorkflow = async (config: any) => {
  const response = await apiClient.post('/workflows', config);
  return response.data;
};

export const getWorkflowStatus = async (workflowId: string) => {
  const response = await apiClient.get(`/workflows/${workflowId}`);
  return response.data;
};
