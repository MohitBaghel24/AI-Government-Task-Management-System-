import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Filter, Plus, Search } from 'lucide-react';
import { listTasks } from '../api/client.js';
import PriorityBadge from '../components/PriorityBadge.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import { SkeletonCard } from '../components/Skeleton.jsx';
import { useAuth } from '../store/auth.js';

const STATUS_FILTERS = ['all', 'pending', 'in_progress', 'completed', 'delayed', 'cancelled'];
const PRIORITY_FILTERS = ['all', 'urgent', 'high', 'medium', 'low'];

export default function TaskList() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const isDfo = user?.role === 'dfo' || user?.role === 'super_admin';
  const [tasks, setTasks] = useState(null);
  const [status, setStatus] = useState('all');
  const [priority, setPriority] = useState('all');
  const [q, setQ] = useState('');

  useEffect(() => {
    listTasks().then(setTasks);
  }, []);

  const filtered = useMemo(() => {
    if (!tasks) return [];
    return tasks.filter((task) => {
      if (status !== 'all' && task.status !== status) return false;
      if (priority !== 'all' && task.priority !== priority) return false;
      if (q && !`${task.title} ${task.task_id} ${task.assigned_to_name || ''}`
          .toLowerCase()
          .includes(q.toLowerCase()))
        return false;
      return true;
    });
  }, [tasks, status, priority, q]);

  return (
    <div className="space-y-4">
      <header className="flex flex-wrap items-center gap-3 justify-between">
        <div>
          <h1 className="text-2xl md:text-3xl font-display text-gov-green-dark">
            {t('nav.tasks')}
          </h1>
          <p className="text-sm text-gov-muted">
            {tasks ? `${filtered.length} / ${tasks.length}` : '…'} {t('nav.tasks').toLowerCase()}
          </p>
        </div>
        {isDfo && (
          <Link to="/tasks/new" className="btn-primary">
            <Plus size={16} />
            {t('task.newTask')}
          </Link>
        )}
      </header>

      <div className="card flex flex-wrap items-center gap-3">
        <div className="pill-input flex-1 min-w-[200px]">
          <Search size={14} className="text-gov-muted" />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={t('task.search')}
            className="bg-transparent text-sm focus:outline-none w-full"
          />
        </div>
        <div className="flex items-center gap-2 text-xs">
          <Filter size={14} className="text-gov-muted" />
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="input !w-auto !py-1 text-xs"
          >
            {STATUS_FILTERS.map((s) => (
              <option key={s} value={s}>
                {s === 'all' ? t('task.all') : t(`task.statusLabels.${s}`)}
              </option>
            ))}
          </select>
          <select
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
            className="input !w-auto !py-1 text-xs"
          >
            {PRIORITY_FILTERS.map((p) => (
              <option key={p} value={p}>
                {p === 'all' ? t('task.priority') : p}
              </option>
            ))}
          </select>
        </div>
      </div>

      {!tasks ? (
        <div className="grid gap-3 md:grid-cols-2">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
      ) : filtered.length === 0 ? (
        <div className="card text-center text-gov-muted py-12">{t('task.noTasks')}</div>
      ) : (
        <ul className="grid gap-3 md:grid-cols-2">
          {filtered.map((task) => (
            <li key={task.id} className="card card-hover">
              <Link to={`/tasks/${task.id}`} className="block">
                <div className="flex items-start justify-between gap-2">
                  <span className="font-mono text-xs text-gov-muted">{task.task_id}</span>
                  <PriorityBadge value={task.priority} />
                </div>
                <div className="font-semibold text-lg mt-1 leading-snug line-clamp-1">
                  {task.title}
                </div>
                <p className="text-sm text-gov-muted mt-1 line-clamp-2">{task.description}</p>
                <div className="flex items-center justify-between mt-3 text-xs">
                  <span className="text-gov-muted">{task.assigned_to_name || '—'}</span>
                  <StatusBadge value={task.status} />
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
