import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { CalendarDays, MapPin } from 'lucide-react';
import { listTasks } from '../api/client.js';
import PriorityBadge from '../components/PriorityBadge.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import { SkeletonCard } from '../components/Skeleton.jsx';
import { useAuth } from '../store/auth.js';

const PRIORITY_ORDER = { urgent: 0, high: 1, medium: 2, low: 3 };

export default function EmployeeDashboard() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const [tasks, setTasks] = useState(null);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    listTasks().then((rows) => {
      rows.sort(
        (a, b) =>
          (PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority]) ||
          new Date(a.deadline) - new Date(b.deadline)
      );
      setTasks(rows);
    });
  }, []);

  const filtered = useMemo(() => {
    if (!tasks) return [];
    if (filter === 'all') return tasks;
    return tasks.filter((t) => t.status === filter);
  }, [tasks, filter]);

  return (
    <div className="space-y-4">
      <section className="rounded-2xl bg-gradient-to-br from-gov-green-deepest to-gov-green-dark text-emerald-50 p-5 shadow-card">
        <div className="text-emerald-200/90 text-xs">{t('app.tagline')}</div>
        <h1 className="text-xl md:text-2xl font-medium mt-0.5">
          नमस्ते, {user?.name}
        </h1>
        <div className="text-sm text-emerald-100/80">
          {user?.designation} · {user?.division_name}
        </div>
      </section>

      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {[
          { id: 'all', label: t('task.all') },
          { id: 'pending', label: t('task.statusLabels.pending') },
          { id: 'in_progress', label: t('task.statusLabels.in_progress') },
          { id: 'completed', label: t('task.statusLabels.completed') },
          { id: 'delayed', label: t('task.statusLabels.delayed') },
        ].map((opt) => (
          <button
            key={opt.id}
            onClick={() => setFilter(opt.id)}
            className={`whitespace-nowrap rounded-full px-3 py-1.5 text-xs ring-1 transition ${
              filter === opt.id
                ? 'bg-gov-green-dark text-white ring-gov-green-dark'
                : 'bg-white text-gov-text ring-gov-border hover:bg-gov-green-soft'
            }`}
          >
            {opt.label}
          </button>
        ))}
      </div>

      {!tasks ? (
        <div className="space-y-3">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      ) : filtered.length === 0 ? (
        <div className="card text-center text-gov-muted py-10">{t('task.noTasks')}</div>
      ) : (
        <ul className="space-y-3">
          {filtered.map((task) => (
            <li key={task.id} className="card card-hover relative overflow-hidden">
              <div
                aria-hidden
                className={`absolute left-0 top-0 bottom-0 w-1 ${
                  task.priority === 'urgent'
                    ? 'bg-gov-urgent'
                    : task.priority === 'high'
                    ? 'bg-orange-500'
                    : task.priority === 'medium'
                    ? 'bg-amber-400'
                    : 'bg-emerald-400'
                }`}
              />
              <div className="flex items-center justify-between flex-wrap gap-2 mb-1">
                <span className="font-mono text-xs text-gov-muted">{task.task_id}</span>
                <div className="flex gap-2">
                  <PriorityBadge value={task.priority} />
                  <StatusBadge value={task.status} />
                </div>
              </div>
              <h3 className="text-lg font-semibold leading-snug">{task.title}</h3>
              <p className="text-sm text-gov-muted mt-1 line-clamp-3">{task.description}</p>
              <div className="flex flex-wrap items-center gap-3 text-xs text-gov-muted mt-3">
                <span className="flex items-center gap-1">
                  <CalendarDays size={12} />
                  {new Date(task.deadline).toLocaleDateString(undefined, {
                    day: '2-digit',
                    month: 'short',
                    year: 'numeric',
                  })}
                </span>
                {task.location && (
                  <span className="flex items-center gap-1">
                    <MapPin size={12} />
                    {task.location}
                  </span>
                )}
              </div>
              <div className="mt-3">
                <Link to={`/tasks/${task.id}`} className="btn-primary text-sm">
                  {task.status === 'pending'
                    ? t('task.start')
                    : t('task.uploadProof')}
                </Link>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
