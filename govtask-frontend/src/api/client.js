import axios from 'axios';
import { useAuth } from '../store/auth.js';

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const api = axios.create({ baseURL });
export const API_BASE = baseURL;

api.interceptors.request.use((config) => {
  const token = useAuth.getState().accessToken;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing = null;
api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config;
    const status = error.response?.status;
    const code = error.response?.data?.detail?.code;

    if (status === 401 && !original._retry) {
      original._retry = true;
      const { refreshToken, setTokens, logout } = useAuth.getState();
      if (!refreshToken || code === 'invalid_refresh') {
        logout();
        return Promise.reject(error);
      }
      try {
        refreshing =
          refreshing || axios.post(`${baseURL}/auth/refresh`, { refresh_token: refreshToken });
        const { data } = await refreshing;
        refreshing = null;
        setTokens(data.access_token, data.refresh_token);
        original.headers.Authorization = `Bearer ${data.access_token}`;
        return api(original);
      } catch (e) {
        refreshing = null;
        logout();
        return Promise.reject(e);
      }
    }
    return Promise.reject(error);
  }
);

// auth
export const loginEmail = (email, password) =>
  api.post('/auth/email/login', { email, password }).then((r) => r.data);
export const startPhone = (phone) =>
  api.post('/auth/phone/start', { phone }).then((r) => r.data);
export const verifyPhone = (phone, otp) =>
  api.post('/auth/phone/verify', { phone, otp }).then((r) => r.data);
export const fetchMe = () => api.get('/auth/me').then((r) => r.data);
export const updateProfile = (payload) =>
  api.patch('/profile/me', payload).then((r) => r.data);

// tasks
export const listTasks = () => api.get('/tasks/').then((r) => r.data);
export const getTask = (id) => api.get(`/tasks/${id}`).then((r) => r.data);
export const createTask = (payload) =>
  api.post('/tasks/create', payload).then((r) => r.data);
export const editTask = (id, payload) =>
  api.patch(`/tasks/${id}`, payload).then((r) => r.data);
export const cancelTask = (id) => api.delete(`/tasks/${id}`).then((r) => r.data);
export const formatTextDraft = (text) =>
  api.post('/tasks/format-text', { text }).then((r) => r.data);
export const voiceCreateDraft = (blob) => {
  const form = new FormData();
  form.append('audio', blob, 'voice.webm');
  return api
    .post('/tasks/voice-create', form, { headers: { 'Content-Type': 'multipart/form-data' } })
    .then((r) => r.data);
};
export const patchTaskStatus = ({ id, status, message, voiceNote }) => {
  const form = new FormData();
  form.append('status_update', status);
  form.append('message', message);
  if (voiceNote) form.append('voice_note', voiceNote, 'note.webm');
  return api
    .patch(`/tasks/${id}/status`, form, { headers: { 'Content-Type': 'multipart/form-data' } })
    .then((r) => r.data);
};
export const taskTimeline = (id) =>
  api.get(`/tasks/${id}/timeline`).then((r) => r.data);
export const letterPdfUrl = (id) => `${baseURL}/tasks/${id}/letter.pdf`;

// employees
export const listEmployees = () => api.get('/employees/').then((r) => r.data);
export const addEmployee = (payload) =>
  api.post('/employees/add', payload).then((r) => r.data);
export const editEmployee = (id, payload) =>
  api.patch(`/employees/${id}`, payload).then((r) => r.data);
export const deactivateEmployee = (id) =>
  api.delete(`/employees/${id}`).then((r) => r.data);

// reports
export const fetchStats = () => api.get('/reports/stats').then((r) => r.data);
export const fetchWeekly = () => api.get('/reports/weekly').then((r) => r.data);
export const fetchPerformance = () =>
  api.get('/reports/performance').then((r) => r.data);
export const fetchDailySummary = () =>
  api.get('/reports/daily-summary').then((r) => r.data);
export const regenerateSummary = () =>
  api.post('/reports/daily-summary/generate').then((r) => r.data);
export const exportReportPdfUrl = () => `${baseURL}/reports/export-pdf`;

// uploads
export const uploadProof = ({ taskId, caption, file }) => {
  const form = new FormData();
  form.append('task_id', taskId);
  form.append('caption', caption);
  form.append('file', file);
  return api
    .post('/uploads/proof', form, { headers: { 'Content-Type': 'multipart/form-data' } })
    .then((r) => r.data);
};
export const listProofs = (taskId) =>
  api.get(`/uploads/${taskId}`).then((r) => r.data);

// notifications
export const listMyNotifications = () =>
  api.get('/notifications/me').then((r) => r.data);
export const listNotificationLog = (taskId) => {
  const path = taskId
    ? `/notifications/log?task_id=${encodeURIComponent(taskId)}`
    : '/notifications/log';
  return api.get(path).then((r) => r.data);
};
