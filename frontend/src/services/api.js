import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Data Sources
export const sourcesAPI = {
  list: () => api.get('/api/sources'),
  get: (id) => api.get(`/api/sources/${id}`),
  create: (data) => api.post('/api/sources', data),
  update: (id, data) => api.put(`/api/sources/${id}`, data),
  delete: (id) => api.delete(`/api/sources/${id}`),
};

// Transformations
export const transformationsAPI = {
  list: () => api.get('/api/transformations'),
  get: (id) => api.get(`/api/transformations/${id}`),
  create: (data) => api.post('/api/transformations', data),
  update: (id, data) => api.put(`/api/transformations/${id}`, data),
  delete: (id) => api.delete(`/api/transformations/${id}`),
};

// Destinations
export const destinationsAPI = {
  list: () => api.get('/api/destinations'),
  get: (id) => api.get(`/api/destinations/${id}`),
  create: (data) => api.post('/api/destinations', data),
  update: (id, data) => api.put(`/api/destinations/${id}`, data),
  delete: (id) => api.delete(`/api/destinations/${id}`),
};

// Pipelines
export const pipelinesAPI = {
  list: () => api.get('/api/pipelines'),
  get: (id) => api.get(`/api/pipelines/${id}`),
  create: (data) => api.post('/api/pipelines', data),
  update: (id, data) => api.put(`/api/pipelines/${id}`, data),
  delete: (id) => api.delete(`/api/pipelines/${id}`),
  getFlow: (id) => api.get(`/api/pipelines/${id}/flow`),
  execute: (id) => api.post(`/api/pipelines/${id}/execute`),
  start: (id) => api.post(`/api/pipelines/${id}/start`),
  stop: (id) => api.post(`/api/pipelines/${id}/stop`),
  getStatus: (id) => api.get(`/api/pipelines/${id}/status`),
};

// Executions
export const executionsAPI = {
  list: (pipelineId) => api.get('/api/executions', { params: { pipeline_id: pipelineId } }),
  get: (id) => api.get(`/api/executions/${id}`),
};

export default api;

