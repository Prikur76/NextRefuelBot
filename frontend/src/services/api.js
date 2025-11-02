import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// Интерцептор для добавления токена
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers['Authorization'] = `Bearer ${token}`;
  return config;
});

// Интерцептор для обработки ошибок
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.reload();
    }
    return Promise.reject(error);
  }
);

export const login = async (username, password) =>
  api.post('/auth/login', { username, password });

export const fetchUsers = () => api.get('/users/');
export const createUser = (payload) => api.post('/users/', payload);
export const updateUser = (id, payload) => api.put(`/users/${id}`, payload);
export const deleteUser = (id) => api.delete(`/users/${id}`);

export const fetchZones = () => api.get('/zones/');
export const createZone = (payload) => api.post('/zones/', payload);
export const deleteZone = (id) => api.delete(`/zones/${id}`);

export const fetchRegions = () => api.get('/regions/');
export const createRegion = (payload) => api.post('/regions/', payload);
export const deleteRegion = (id) => api.delete(`/regions/${id}`);
