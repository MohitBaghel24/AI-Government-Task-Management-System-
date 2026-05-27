import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  AlertTriangle,
  Brain,
  CheckCircle2,
  ClipboardList,
  Clock,
  Flame,
  Lightbulb,
  RefreshCw,
  Sparkles,
} from 'lucide-react';
import {
  fetchDailySummary,
  fetchPerformance,
  fetchStats,
  fetchWeekly,
  listTasks,
  regenerateSummary,
} from '../api/client.js';
import { useAuth } from '../store/auth.js';
import StatCard from '../components/StatCard.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import PriorityBadge from '../components/PriorityBadge.jsx';
import { SkeletonCard, SkeletonRow } from '../components/Skeleton.jsx';
import EmployeeDashboard from './EmployeeDashboard.jsx';

const COLORS = ['#1a4731', '#4caf7d', '#c9a227', '#e07b39', '#c0392b'];

export default function Dashboard() {
  const { user } = useAuth();
  const isDfo = user?.role === 'dfo' || user?.role === 'super_admin';
  if (!isDfo) return <EmployeeDashboard />;
  return <DfoDashboard />;
}

function DfoDashboard() {
  const { t } = useTranslation();
  const [stats, setStats] = useState(null);
  const [weekly, setWeekly] = useState([]);
  const [summary, setSummary] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [perf, setPerf] = useState([]);
  const [busy, setBusy] = useState(false);

  const refresh = async () => {
    const [s, w, sum, ts, p] = await Promise.all([
      fetchStats(),
      fetchWeekly(),
      fetchDailySummary().catch(() => null),
      listTasks(),
      fetchPerformance(),
    ]);
    setStats(s);
    setWeekly(w);
    setSummary(sum);
    setTasks(ts);
    setPerf(p);
  };

  useEffect(() => {
    refresh();
  }, []);

  const handleRegenerate = async () => {
    setBusy(true);
    try {
      const s = await regenerateSummary();
      setSummary(s);
    } finally {
      setBusy(false);
    }
  };

  const insights = buildInsights(stats, perf, tasks);

  return (
    <div className="space-y-5">
      {/* 5 stat cards across the top */}
      <section className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 md:gap-4">
        {!stats ? (
          Array.from({ length: 5 }).map((_, i) => <SkeletonCard key={i} />)
        ) : (
          <>
            <StatCard
              label="Total Tasks"
              value={stats.total}
              icon={ClipboardList}
              accent="blue"
            />
            <StatCard label="Pending" value={stats.pending} icon={Clock} accent="amber" />
            <StatCard
              label="Completed"
              value={stats.completed}
              icon={CheckCircle2}
              accent="green"
            />
            <StatCard
              label="Delayed"
              value={stats.delayed}
              icon={AlertTriangle}
              accent="red"
            />
            <StatCard label="Urgent" value={stats.urgent} icon={Flame} accent="orange" />
          </>
        )}
      </section>

      {/* Recent Tasks + AI Insights */}
      <section className="grid lg:grid-cols-3 gap-4">
        <div className="card lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Recent Tasks</h2>
            <Link
              to="/tasks"
              className="text-xs text-gov-green-dark hover:underline"
            >
              View all →
            </Link>
          </div>
          {tasks.length === 0 ? (
            <div className="text-sm text-gov-muted text-center py-10">
              {t('task.noTasks')}
            </div>
          ) : (
            <div className="overflow-x-auto -mx-1">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gov-bg/60 text-gov-muted text-[12px]">
                    <th className="text-left font-medium px-3 py-2 rounded-l-lg">
                      Task ID
                    </th>
                    <th className="text-left font-medium px-3 py-2">Title</th>
                    <th className="text-left font-medium px-3 py-2">Assignee</th>
                    <th className="text-left font-medium px-3 py-2">Status</th>
                    <th className="text-left font-medium px-3 py-2">Priority</th>
                    <th className="text-left font-medium px-3 py-2 rounded-r-lg">
                      Action
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {tasks.slice(0, 6).map((task) => (
                    <tr
                      key={task.id}
                      className="border-b border-gov-border last:border-0"
                    >
                      <td className="px-3 py-3 font-mono text-xs">
                        {task.task_id}
                      </td>
                      <td className="px-3 py-3 max-w-[20ch] truncate">
                        {task.title}
                      </td>
                      <td className="px-3 py-3">
                        {task.assigned_to_name || '—'}
                      </td>
                      <td className="px-3 py-3">
                        <StatusBadge value={task.status} />
                      </td>
                      <td className="px-3 py-3">
                        <PriorityBadge value={task.priority} />
                      </td>
                      <td className="px-3 py-3">
                        <Link
                          to={`/tasks/${task.id}`}
                          className="text-gov-green-dark text-sm hover:underline font-medium"
                        >
                          View
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* AI Insights side panel */}
        <aside className="card flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold">AI Insights</h2>
            <span className="grid place-items-center w-7 h-7 rounded-lg bg-gov-green-soft text-gov-green-dark">
              <Brain size={14} />
            </span>
          </div>
          <div className="space-y-3 flex-1">
            {insights.map((ins) => (
              <div
                key={ins.title}
                className="rounded-xl border border-gov-border bg-gov-panel p-3"
              >
                <div className="flex items-start gap-2">
                  <span
                    className={`grid place-items-center w-7 h-7 rounded-lg ${ins.iconBg} shrink-0`}
                  >
                    <ins.icon size={14} className={ins.iconColor} />
                  </span>
                  <div className="text-sm leading-relaxed">
                    <span className="font-semibold text-gov-text">
                      {ins.title}:
                    </span>{' '}
                    <span className="text-gov-text/80">{ins.body}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Daily AI summary, optional */}
          {summary && (
            <div className="mt-4 pt-3 border-t border-gov-border">
              <div className="flex items-center justify-between mb-2">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-gov-muted">
                  {t('reports.summary')}
                </h3>
                <button
                  onClick={handleRegenerate}
                  disabled={busy}
                  className="btn-ghost p-1"
                  title={t('reports.regenerate')}
                >
                  <RefreshCw size={12} className={busy ? 'animate-spin' : ''} />
                </button>
              </div>
              <pre className="whitespace-pre-wrap text-[11px] leading-relaxed text-gov-text/80">
                {summary.summary_text}
              </pre>
              {summary.is_fallback && (
                <div className="mt-1 text-[10px] text-amber-700">
                  {t('reports.fallbackNotice')}
                </div>
              )}
            </div>
          )}
        </aside>
      </section>

      {/* Weekly chart + completion donut */}
      <section className="grid lg:grid-cols-3 gap-4">
        <div className="card lg:col-span-2">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold">{t('reports.weekly')}</h2>
            <span className="text-xs text-gov-muted">
              {t('reports.createdVsCompleted')}
            </span>
          </div>
          {weekly.length === 0 ? (
            <SkeletonRow />
          ) : (
            <div className="h-56 -ml-2">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={weekly.map((p) => ({
                    day: new Date(p.day).toLocaleDateString(undefined, {
                      day: '2-digit',
                      month: 'short',
                    }),
                    Created: p.created,
                    Completed: p.completed,
                  }))}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e6efe7" />
                  <XAxis dataKey="day" tick={{ fontSize: 11 }} stroke="#6b7c6e" />
                  <YAxis
                    tick={{ fontSize: 11 }}
                    stroke="#6b7c6e"
                    allowDecimals={false}
                  />
                  <Tooltip
                    contentStyle={{
                      borderRadius: 8,
                      border: '1px solid #dfe6df',
                      fontSize: 12,
                    }}
                  />
                  <Bar dataKey="Created" fill="#4caf7d" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="Completed" fill="#1a4731" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="card flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold">{t('reports.completionRatio')}</h2>
            <span className="text-xs text-gov-muted">
              {stats && stats.total
                ? Math.round((stats.completed / stats.total) * 100)
                : 0}
              %
            </span>
          </div>
          <div className="h-44">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={
                    stats && stats.total
                      ? [
                          { name: 'Completed', value: stats.completed },
                          { name: 'In progress', value: stats.in_progress },
                          { name: 'Pending', value: stats.pending },
                          { name: 'Delayed', value: stats.delayed },
                        ].filter((d) => d.value > 0)
                      : [{ name: 'Empty', value: 1 }]
                  }
                  innerRadius={48}
                  outerRadius={68}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {[0, 1, 2, 3].map((i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    borderRadius: 8,
                    border: '1px solid #dfe6df',
                    fontSize: 12,
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <div className="flex justify-end">
        <Link to="/tasks/new" className="btn-primary">
          <Sparkles size={16} />
          {t('task.newTask')}
        </Link>
      </div>
    </div>
  );
}

function buildInsights(stats, perf, tasks) {
  const insights = [];
  if (stats?.delayed > 0) {
    insights.push({
      title: 'Predictive Analysis',
      body: `${stats.delayed} task(s) past their deadline. High risk of escalation; consider reassigning.`,
      icon: AlertTriangle,
      iconBg: 'bg-red-50',
      iconColor: 'text-red-600',
    });
  }
  if (stats?.urgent > 0) {
    insights.push({
      title: 'Urgent Backlog',
      body: `${stats.urgent} urgent task(s) currently open. Prioritise these in today's plan.`,
      icon: Flame,
      iconBg: 'bg-orange-50',
      iconColor: 'text-orange-600',
    });
  }
  const top = perf
    ?.filter((p) => p.completed > 0)
    .sort((a, b) => b.completed - a.completed)[0];
  if (top) {
    insights.push({
      title: 'Efficiency Tip',
      body: `Reallocate resources from low-output beats to faster completion of delayed tasks. Top performer: ${top.name}.`,
      icon: Lightbulb,
      iconBg: 'bg-amber-50',
      iconColor: 'text-amber-600',
    });
  }
  if (insights.length === 0) {
    insights.push({
      title: 'Operations Healthy',
      body: `${tasks?.length || 0} task(s) tracked, no immediate red flags. Generate a new task or review reports.`,
      icon: CheckCircle2,
      iconBg: 'bg-emerald-50',
      iconColor: 'text-emerald-700',
    });
  }
  return insights.slice(0, 3);
}
