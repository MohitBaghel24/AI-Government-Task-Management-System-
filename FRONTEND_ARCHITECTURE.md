# GovTask AI — Frontend Architecture

**Version:** 1.0 | **Framework:** React 18 + Vite | **State Management:** Zustand

---

## 🏗️ Project Structure

```
govtask-frontend/
├── src/
│   ├── main.jsx                    # Entry point
│   ├── App.jsx                     # Root component + routing
│   ├── index.css                   # Global styles
│   │
│   ├── api/
│   │   └── client.js               # Axios instance + interceptors
│   │
│   ├── components/                 # Reusable UI components
│   │   ├── CommandPalette.jsx
│   │   ├── Layout.jsx              # Main layout wrapper
│   │   ├── Modal.jsx
│   │   ├── PriorityBadge.jsx
│   │   ├── Skeleton.jsx            # Loading placeholder
│   │   ├── StatCard.jsx            # Dashboard stat cards
│   │   ├── StatusBadge.jsx
│   │   ├── Toast.jsx               # Notification toasts
│   │   └── VoiceRecorder.jsx       # Audio recording component
│   │
│   ├── pages/                      # Page-level components (routes)
│   │   ├── Login.jsx               # Login screen (public)
│   │   ├── Dashboard.jsx           # DFO admin dashboard
│   │   ├── EmployeeDashboard.jsx   # Field staff dashboard
│   │   ├── CreateTask.jsx          # Task creation (AI voice + text)
│   │   ├── TaskDetail.jsx          # Task detail view + proof gallery
│   │   ├── TaskList.jsx            # Filterable task list
│   │   ├── Employees.jsx           # Employee management (DFO)
│   │   ├── Reports.jsx             # Analytics & reports
│   │   ├── Notifications.jsx       # Notification center
│   │   └── Settings.jsx            # User profile settings
│   │
│   ├── store/                      # State management (Zustand)
│   │   ├── auth.js                 # Authentication state
│   │   ├── tasks.js                # Task CRUD state
│   │   ├── notifications.js        # Notification state
│   │   └── ui.js                   # UI state (modals, toasts)
│   │
│   ├── hooks/                      # Custom React hooks
│   │   ├── useAuth.js              # Authentication hook
│   │   ├── useTasks.js             # Task data fetching
│   │   ├── useNotifications.js     # Notification polling
│   │   └── usePagination.js        # Pagination logic
│   │
│   ├── utils/                      # Utility functions
│   │   ├── api.js                  # API wrapper functions
│   │   ├── formatters.js           # Date, currency, text formatters
│   │   ├── validation.js           # Form validation helpers
│   │   └── constants.js            # App constants (URLs, magic numbers)
│   │
│   ├── i18n/                       # Internationalization
│   │   ├── index.js                # i18next config
│   │   ├── en.json                 # English translations
│   │   └── hi.json                 # Hindi translations
│   │
│   └── test/                       # Unit & component tests
│       ├── setup.js                # Jest + Testing Library setup
│       └── *.test.jsx              # Component tests
│
├── public/
│   └── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
├── postcss.config.js
└── .env.example
```

---

## 🔄 Component Hierarchy

```
<App>
├─ <Route path="/login" element={<Login />} />
│
└─ <ProtectedRoute>  (JWT validation)
   ├─ <Layout>  (Header + Sidebar)
   │  ├─ <Header>
   │  │  ├─ Logo
   │  │  ├─ Search / Command Palette
   │  │  └─ User Menu
   │  │
   │  ├─ <Sidebar>
   │  │  ├─ Dashboard
   │  │  ├─ Tasks
   │  │  ├─ Employees (if DFO)
   │  │  ├─ Reports (if DFO)
   │  │  ├─ Notifications
   │  │  └─ Settings
   │  │
   │  └─ <MainContent>
   │     ├─ <Route path="/" element={<Dashboard />} />
   │     ├─ <Route path="/tasks" element={<TaskList />} />
   │     ├─ <Route path="/tasks/new" element={<CreateTask />} />
   │     ├─ <Route path="/tasks/:id" element={<TaskDetail />} />
   │     ├─ <Route path="/employees" element={<Employees />} />
   │     ├─ <Route path="/reports" element={<Reports />} />
   │     ├─ <Route path="/notifications" element={<Notifications />} />
   │     └─ <Route path="/settings" element={<Settings />} />
   │
   ├─ <Toast> (Global notification)
   ├─ <Modal> (Global modal)
   └─ <CommandPalette /> (Global search/shortcuts)
```

---

## 🎯 Core Concepts

### 1. State Management (Zustand)

**Auth Store:**
```javascript
// store/auth.js
import { create } from 'zustand';

export const useAuth = create((set) => ({
  user: null,
  token: localStorage.getItem('auth_token'),
  isAuthenticated: !!localStorage.getItem('auth_token'),
  isLoading: false,
  error: null,

  // Actions
  login: async (email, password) => {
    set({ isLoading: true });
    try {
      const response = await api.post('/auth/login', { email, password });
      set({ 
        user: response.user,
        token: response.access_token,
        isAuthenticated: true,
        error: null
      });
      localStorage.setItem('auth_token', response.access_token);
    } catch (error) {
      set({ error: error.message });
    } finally {
      set({ isLoading: false });
    }
  },

  logout: () => {
    set({ user: null, token: null, isAuthenticated: false });
    localStorage.removeItem('auth_token');
  }
}));
```

**Task Store:**
```javascript
// store/tasks.js
export const useTasks = create((set) => ({
  tasks: [],
  selectedTask: null,
  filters: { status: 'all', priority: 'all', sort: 'deadline' },
  
  fetchTasks: async (filters) => {
    const response = await api.get('/tasks', { params: filters });
    set({ tasks: response.tasks });
  },
  
  createTask: async (taskData) => {
    const response = await api.post('/tasks', taskData);
    set((state) => ({ tasks: [response, ...state.tasks] }));
  },
  
  selectTask: (task) => set({ selectedTask: task }),
  
  setFilters: (filters) => set({ filters })
}));
```

### 2. API Client with Interceptors

```javascript
// api/client.js
import axios from 'axios';
import { useAuth } from '../store/auth';

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
});

// Request interceptor: Add JWT token
client.interceptors.request.use((config) => {
  const token = useAuth.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor: Handle 401 (token expired)
client.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      useAuth.getState().logout();
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default client;
```

### 3. Custom Hooks

```javascript
// hooks/useTasks.js
import { useEffect } from 'react';
import { useTasks as useTasksStore } from '../store/tasks';
import client from '../api/client';

export const useTasks = (filters = {}) => {
  const { tasks, fetchTasks, isLoading } = useTasksStore();

  useEffect(() => {
    fetchTasks(filters);
  }, [JSON.stringify(filters)]);

  return { tasks, isLoading };
};

// hooks/useAsync.js - Generic hook for async operations
export const useAsync = (asyncFunction, immediate = true) => {
  const [status, setStatus] = useState('idle');
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  const execute = useCallback(async (...args) => {
    setStatus('pending');
    try {
      const response = await asyncFunction(...args);
      setData(response);
      setStatus('success');
      return response;
    } catch (err) {
      setError(err);
      setStatus('error');
    }
  }, [asyncFunction]);

  useEffect(() => {
    if (immediate) execute();
  }, [execute, immediate]);

  return { execute, status, data, error };
};
```

---

## 🎭 Page Components

### 1. Dashboard (DFO)

**Purpose:** Overview of task status, KPIs, and AI insights

```jsx
// pages/Dashboard.jsx
import { useState, useEffect } from 'react';
import { useTasks } from '../store/tasks';
import StatCard from '../components/StatCard';
import { LineChart, BarChart, PieChart } from 'recharts';
import client from '../api/client';

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const data = await client.get('/reports/dashboard');
        setSummary(data);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  if (loading) return <DashboardSkeleton />;

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        <StatCard icon="📋" value={summary.total_tasks} label="Total Tasks" />
        <StatCard icon="⏱" value={summary.pending} label="Pending" color="warning" />
        <StatCard icon="✓" value={summary.completed} label="Completed" color="success" />
        <StatCard icon="⚠" value={summary.delayed} label="Delayed" color="danger" />
        <StatCard icon="⚡" value={summary.urgent} label="Urgent" color="critical" />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">Task Completion Trend</h3>
          <LineChart data={summary.daily_data} />
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">By Priority</h3>
          <PieChart data={summary.by_priority} />
        </div>
      </div>

      {/* Recent Tasks */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold mb-4">Recent Tasks</h3>
        <TaskList tasks={summary.recent_tasks} compact={true} />
      </div>

      {/* AI Insights */}
      <AIInsights insights={summary.ai_insights} />
    </div>
  );
}
```

### 2. CreateTask (With Voice + AI)

**Purpose:** Create tasks via voice input or text with AI extraction

```jsx
// pages/CreateTask.jsx
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import VoiceRecorder from '../components/VoiceRecorder';
import client from '../api/client';
import { useToast } from '../store/ui';

export default function CreateTask() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    priority: 'medium',
    deadline: '',
    assigned_to: '',
    location: '',
    language: 'hi'
  });
  const [transcript, setTranscript] = useState('');
  const [aiPreview, setAiPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const { addToast } = useToast();

  const handleVoiceEnd = async (audioBlob) => {
    // Send to backend for transcription
    const formData = new FormData();
    formData.append('voice_file', audioBlob);
    
    try {
      const response = await client.post('/tasks/transcribe', formData);
      setTranscript(response.transcript);
      // AI extraction happens here too
      setAiPreview(response.preview);
    } catch (error) {
      addToast('Failed to transcribe audio', 'error');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const data = new FormData();
      data.append('text_description', transcript);
      data.append('priority', formData.priority);
      data.append('deadline', formData.deadline);
      data.append('assigned_to', formData.assigned_to);
      data.append('location', formData.location);
      data.append('language', formData.language);

      const response = await client.post('/tasks', data);
      addToast('Task created successfully', 'success');
      navigate(`/tasks/${response.id}`);
    } catch (error) {
      addToast(error.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-3xl font-bold">Create New Task</h1>

      {/* Voice Input */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Describe the Task</h2>
        <VoiceRecorder onEnd={handleVoiceEnd} />
        
        {transcript && (
          <div className="mt-4 p-4 bg-gray-50 rounded">
            <p className="text-sm text-gray-600">Transcript:</p>
            <p className="mt-2">{transcript}</p>
          </div>
        )}
      </div>

      {/* AI Preview */}
      {aiPreview && (
        <div className="bg-blue-50 p-6 rounded-lg border border-blue-200">
          <h2 className="text-lg font-semibold mb-4">AI-Generated Preview</h2>
          <div className="space-y-3">
            <p><strong>Task:</strong> {aiPreview.title}</p>
            <p><strong>Location:</strong> {aiPreview.location}</p>
            <p><strong>Action:</strong> {aiPreview.action}</p>
            <p><strong>Deadline:</strong> {aiPreview.deadline}</p>
          </div>
        </div>
      )}

      {/* Form */}
      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow space-y-4">
        <div>
          <label className="block text-sm font-medium mb-2">Deadline *</label>
          <input 
            type="datetime-local" 
            value={formData.deadline}
            onChange={(e) => setFormData({ ...formData, deadline: e.target.value })}
            required
            className="w-full border rounded px-3 py-2"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Priority *</label>
          <select 
            value={formData.priority}
            onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
            className="w-full border rounded px-3 py-2"
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="urgent">Urgent</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Assign to Employee *</label>
          <select 
            value={formData.assigned_to}
            onChange={(e) => setFormData({ ...formData, assigned_to: e.target.value })}
            required
            className="w-full border rounded px-3 py-2"
          >
            <option value="">Select employee...</option>
            {/* Fetch employees from API */}
          </select>
        </div>

        <button 
          type="submit"
          disabled={loading}
          className="w-full bg-green-600 text-white py-2 rounded font-medium hover:bg-green-700 disabled:bg-gray-400"
        >
          {loading ? 'Creating...' : 'Create Task'}
        </button>
      </form>
    </div>
  );
}
```

### 3. TaskDetail

**Purpose:** View task, upload proofs, add status updates

```jsx
// pages/TaskDetail.jsx
import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import ProofGallery from '../components/ProofGallery';
import StatusTimeline from '../components/StatusTimeline';
import client from '../api/client';

export default function TaskDetail() {
  const { id } = useParams();
  const [task, setTask] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('details');

  useEffect(() => {
    const fetchTask = async () => {
      try {
        const data = await client.get(`/tasks/${id}`);
        setTask(data);
      } finally {
        setLoading(false);
      }
    };
    fetchTask();
  }, [id]);

  if (loading) return <TaskDetailSkeleton />;
  if (!task) return <div>Task not found</div>;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white p-6 rounded-lg shadow">
        <div className="flex justify-between items-start mb-4">
          <div>
            <p className="text-sm text-gray-600">Task ID: {task.task_id}</p>
            <h1 className="text-3xl font-bold mt-2">{task.title}</h1>
          </div>
          <div className="flex gap-2">
            <StatusBadge status={task.status} />
            <PriorityBadge priority={task.priority} />
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div>
            <p className="text-gray-600">Location</p>
            <p className="font-medium">{task.location}</p>
          </div>
          <div>
            <p className="text-gray-600">Deadline</p>
            <p className="font-medium">{new Date(task.deadline).toLocaleDateString()}</p>
          </div>
          <div>
            <p className="text-gray-600">Assigned to</p>
            <p className="font-medium">{task.assigned_to.name}</p>
          </div>
          <div>
            <p className="text-gray-600">Created by</p>
            <p className="font-medium">{task.assigned_by.name}</p>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-4 border-b">
        {['details', 'proofs', 'timeline', 'updates'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`py-2 px-4 font-medium border-b-2 transition ${
              activeTab === tab
                ? 'border-green-600 text-green-600'
                : 'border-transparent text-gray-600 hover:text-gray-800'
            }`}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === 'details' && (
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-4">Task Description</h2>
          <p className="text-gray-700 whitespace-pre-wrap">{task.description}</p>

          <div className="mt-6 p-4 bg-gray-50 rounded">
            <h3 className="font-medium mb-2">Government Letter</h3>
            <p className="text-sm text-gray-600 mb-3">{task.formatted_letter}</p>
            <button className="text-blue-600 hover:underline">Download PDF</button>
          </div>
        </div>
      )}

      {activeTab === 'proofs' && (
        <ProofGallery taskId={id} proofs={task.proofs} />
      )}

      {activeTab === 'timeline' && (
        <StatusTimeline timeline={task.timeline} />
      )}

      {activeTab === 'updates' && (
        <TaskUpdates taskId={id} updates={task.updates} />
      )}
    </div>
  );
}
```

---

## 🛠️ Utility Functions

### API Wrapper Functions

```javascript
// utils/api.js
import client from '../api/client';

export const tasksAPI = {
  getAll: (filters) => client.get('/tasks', { params: filters }),
  getOne: (id) => client.get(`/tasks/${id}`),
  create: (data) => client.post('/tasks', data),
  update: (id, data) => client.patch(`/tasks/${id}`, data),
  delete: (id) => client.delete(`/tasks/${id}`),
  addUpdate: (taskId, data) => client.post(`/tasks/${taskId}/updates`, data),
  addProof: (taskId, data) => client.post(`/tasks/${taskId}/proofs`, data)
};

export const employeesAPI = {
  getAll: (filters) => client.get('/employees', { params: filters }),
  getOne: (id) => client.get(`/employees/${id}`),
  create: (data) => client.post('/employees', data),
  update: (id, data) => client.patch(`/employees/${id}`, data),
  deactivate: (id) => client.patch(`/employees/${id}/deactivate`)
};

export const reportsAPI = {
  getDashboard: () => client.get('/reports/dashboard'),
  getCompletion: (filters) => client.get('/reports/completion', { params: filters }),
  getWeekly: () => client.get('/reports/weekly'),
  export: (type, format) => client.get('/reports/export', { 
    params: { type, format },
    responseType: 'blob'
  })
};
```

### Formatters

```javascript
// utils/formatters.js
export const formatDate = (date, format = 'short') => {
  const d = new Date(date);
  if (format === 'short') {
    return d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric', year: '2-digit' });
  }
  return d.toLocaleDateString('en-IN');
};

export const formatTime = (date) => {
  return new Date(date).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
};

export const formatDateTime = (date) => {
  return `${formatDate(date)} ${formatTime(date)}`;
};

export const formatPriority = (priority) => {
  const map = {
    low: 'Low Priority',
    medium: 'Medium Priority',
    high: 'High Priority',
    urgent: 'Urgent'
  };
  return map[priority] || priority;
};

export const formatStatus = (status) => {
  const map = {
    pending: 'Pending',
    in_progress: 'In Progress',
    completed: 'Completed',
    on_hold: 'On Hold',
    escalated: 'Escalated',
    rejected: 'Rejected'
  };
  return map[status] || status;
};

export const calculateTimeRemaining = (deadline) => {
  const now = new Date();
  const d = new Date(deadline);
  const diff = d - now;
  
  if (diff < 0) return 'Overdue';
  const hours = Math.floor(diff / (1000 * 60 * 60));
  const days = Math.floor(hours / 24);
  
  if (days > 0) return `${days} day${days > 1 ? 's' : ''} left`;
  if (hours > 0) return `${hours} hour${hours > 1 ? 's' : ''} left`;
  return 'Due soon';
};
```

---

## 🌐 Internationalization (i18n)

```javascript
// i18n/index.js
import i18next from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import enTranslations from './en.json';
import hiTranslations from './hi.json';

i18next
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources: {
      en: { translation: enTranslations },
      hi: { translation: hiTranslations }
    },
    fallbackLng: 'en',
    interpolation: { escapeValue: false }
  });

// en.json
{
  "sidebar": {
    "dashboard": "Dashboard",
    "tasks": "Tasks",
    "employees": "Employees",
    "reports": "Reports",
    "notifications": "Notifications",
    "settings": "Settings"
  },
  "taskDetail": {
    "title": "Task Details",
    "location": "Location",
    "deadline": "Deadline",
    "priority": "Priority",
    "status": "Status",
    "assignedTo": "Assigned To",
    "createdBy": "Created By"
  }
}

// hi.json
{
  "sidebar": {
    "dashboard": "डैशबोर्ड",
    "tasks": "कार्य",
    "employees": "कर्मचारी",
    "reports": "रिपोर्ट",
    "notifications": "सूचनाएं",
    "settings": "सेटिंग्स"
  },
  ...
}

// Usage in component
import { useTranslation } from 'react-i18next';

function MyComponent() {
  const { t, i18n } = useTranslation();
  
  return (
    <>
      <h1>{t('taskDetail.title')}</h1>
      <button onClick={() => i18n.changeLanguage('hi')}>हिंदी</button>
    </>
  );
}
```

---

## 🧪 Testing Strategy

### Unit Tests (Vitest + React Testing Library)

```javascript
// test/PriorityBadge.test.jsx
import { render, screen } from '@testing-library/react';
import PriorityBadge from '../components/PriorityBadge';

describe('PriorityBadge', () => {
  it('renders high priority with red background', () => {
    render(<PriorityBadge priority="high" />);
    const badge = screen.getByText('High');
    expect(badge.parentElement).toHaveClass('bg-red-500');
  });

  it('displays correct priority level', () => {
    const { rerender } = render(<PriorityBadge priority="low" />);
    expect(screen.getByText('Low')).toBeInTheDocument();
    
    rerender(<PriorityBadge priority="urgent" />);
    expect(screen.getByText('Urgent')).toBeInTheDocument();
  });
});
```

### Component Story (Storybook)

```javascript
// components/PriorityBadge.stories.jsx
import PriorityBadge from './PriorityBadge';

export default {
  title: 'Components/PriorityBadge',
  component: PriorityBadge,
  argTypes: {
    priority: {
      control: { type: 'select', options: ['low', 'medium', 'high', 'urgent'] }
    }
  }
};

export const Low = { args: { priority: 'low' } };
export const Medium = { args: { priority: 'medium' } };
export const High = { args: { priority: 'high' } };
export const Urgent = { args: { priority: 'urgent' } };
```

---

## 📦 Build & Deployment

### Development

```bash
# Install dependencies
npm install

# Start dev server (http://localhost:5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Environment Variables

```
# .env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=GovTask AI
VITE_LOG_LEVEL=debug

# Production (.env.production)
VITE_API_BASE_URL=https://api.govtask.gov.in
VITE_LOG_LEVEL=error
```

### Build Output

```
dist/
├── index.html              # Entry point
├── assets/
│   ├── index-abc123.js    # Main bundle
│   ├── index-abc123.css   # Styles
│   └── vendor-xyz789.js   # Vendor libs
└── favicon.ico
```

---

## 🔐 Security Best Practices

### Authentication Flow

```
┌─ User visits /login
│
├─ Enters credentials
│
├─ [POST /auth/login]
│
├─ Server returns { access_token, refresh_token }
│
├─ Store in secure HttpOnly cookies (recommended)
│  OR sessionStorage (less secure)
│
├─ Attach to headers:
│  Authorization: Bearer {access_token}
│
├─ On 401 response:
│  ├─ Attempt refresh with refresh_token
│  ├─ If fails → logout, redirect to /login
│  └─ Retry original request
│
└─ Protected routes wrapped in <ProtectedRoute>
```

### CSRF Protection

```javascript
// API client adds CSRF token to headers
client.interceptors.request.use((config) => {
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;
  if (csrfToken) {
    config.headers['X-CSRF-Token'] = csrfToken;
  }
  return config;
});
```

### Input Sanitization

```javascript
// DOMPurify for rich text content
import DOMPurify from 'dompurify';

const cleanHTML = DOMPurify.sanitize(userInput, { 
  ALLOWED_TAGS: ['b', 'i', 'em', 'strong', 'p', 'br'],
  ALLOWED_ATTR: []
});
```

---

## 🚀 Performance Optimization

### Code Splitting

```javascript
// Dynamic imports for lazy loading
const Dashboard = React.lazy(() => import('./pages/Dashboard'));
const Reports = React.lazy(() => import('./pages/Reports'));

// Suspense boundary
<Suspense fallback={<LoadingSpinner />}>
  <Dashboard />
</Suspense>
```

### Memoization

```javascript
// Prevent unnecessary re-renders
const TaskCard = React.memo(({ task }) => {
  return <div>{task.title}</div>;
}, (prevProps, nextProps) => {
  return prevProps.task.id === nextProps.task.id;
});
```

### Image Optimization

```javascript
// Lazy load images
<img 
  src="task-proof.jpg"
  loading="lazy"
  alt="Task proof"
  width="400"
  height="300"
/>
```

---

## 📚 Related Documents

- [System Architecture](./SYSTEM_ARCHITECTURE.md)
- [API Design](./API_DESIGN.md)
- [UI/UX Design System](./UI_UX_DESIGN.md)
- [Database Schema](./DATABASE_SCHEMA.md)
