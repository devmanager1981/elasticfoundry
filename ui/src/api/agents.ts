import apiClient from './client';

export const getAgents = async () => {
  const response = await apiClient.get('/agents');
  return response.data;
};

export const getAgent = async (agentId: string) => {
  const response = await apiClient.get(`/agents/${agentId}`);
  return response.data;
};

export const testAgent = async (agentId: string, message: string) => {
  const response = await apiClient.post(`/agents/${agentId}/test`, { message });
  return response.data;
};

export const exportAgent = async (agentId: string) => {
  const response = await apiClient.get(`/agents/${agentId}/export`, {
    responseType: 'blob',
  });
  return response.data;
};
