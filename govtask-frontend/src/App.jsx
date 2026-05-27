import { useEffect } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from './store/auth.js';
import { fetchMe } from './api/client.js';
import Layout from './components/Layout.jsx';
import Login from './pages/Login.jsx';
import Dashboard from './pages/Dashboard.jsx';
import TaskList from './pages/TaskList.jsx';
import TaskDetail from './pages/TaskDetail.jsx';
import CreateTask from './pages/CreateTask.jsx';
import Employees from './pages/Employees.jsx';
import Reports from './pages/Reports.jsx';
import Notifications from './pages/Notifications.jsx';
import SettingsPage from './pages/Settings.jsx';
import ConnectionTest from './pages/ConnectionTest.jsx';

function ProtectedRoute({ children, role }) {
  const { user, accessToken } = useAuth();
  const location = useLocation();
  if (!accessToken) return <Navigate to="/login" state={{ from: location }} replace />;
  if (!user) return null;
  if (role && !role.includes(user.role)) return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  const { user, accessToken, setUser, logout } = useAuth();
  const { i18n } = useTranslation();

  useEffect(() => {
    document.documentElement.lang = i18n.language;
  }, [i18n.language]);

  useEffect(() => {
    if (accessToken && !user) {
      fetchMe()
        .then(setUser)
        .catch(() => logout());
    }
  }, [accessToken, user]);

  useEffect(() => {
    if (user?.preferred_language && i18n.language !== user.preferred_language) {
      i18n.changeLanguage(user.preferred_language);
    }
  }, [user]);

  return (
    <Routes>
      <Route path="/test" element={<ConnectionTest />} />
      <Route path="/login" element={<Login />} />
      <Route element={<ProtectedRoute><Layout /></ProtectedRoute>}>
        <Route index element={<Dashboard />} />
        <Route path="tasks" element={<TaskList />} />
        <Route
          path="tasks/new"
          element={
            <ProtectedRoute role={['dfo', 'super_admin']}>
              <CreateTask />
            </ProtectedRoute>
          }
        />
        <Route path="tasks/:id" element={<TaskDetail />} />
        <Route
          path="employees"
          element={
            <ProtectedRoute role={['dfo', 'super_admin']}>
              <Employees />
            </ProtectedRoute>
          }
        />
        <Route
          path="reports"
          element={
            <ProtectedRoute role={['dfo', 'super_admin']}>
              <Reports />
            </ProtectedRoute>
          }
        />
        <Route path="notifications" element={<Notifications />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
