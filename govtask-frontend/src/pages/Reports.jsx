import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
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
import { Brain, Download, RefreshCw } from 'lucide-react';
import {
  exportReportPdfUrl,
  fetchDailySummary,
  fetchPerformance,
  fetchWeekly,
  regenerateSummary,
} from '../api/client.js';

const COLORS = ['#1a4731', '#4caf7d', '#c9a227', '#e07b39', '#c0392b'];

export default function Reports() {
  const { t } = useTranslation();
  const [perf, setPerf] = useState([]);
  const [weekly, setWeekly] = useState([]);
  const [summary, setSummary] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    fetchPerformance().then(setPerf);
    fetchWeekly().then(setWeekly);
    fetchDailySummary().then(setSummary).catch(() => null);
  }, []);

  const handleRegen = async () => {
    setBusy(true);
    try {
      const s = await regenerateSummary();
      setSummary(s);
    } finally {
      setBusy(false);
    }
  };

  const totalAssigned = perf.reduce((s, r) => s + r.assigned, 0);
  const totalCompleted = perf.reduce((s, r) => s + r.completed, 0);
  const completionRatio = totalAssigned
    ? Math.round((totalCompleted / totalAssigned) * 100)
    : 0;

  const distribution = [
    { name: 'Completed', value: totalCompleted },
    {
      name: 'In progress / pending',
      value: perf.reduce((s, r) => s + r.pending, 0),
    },
    {
      name: 'Delayed',
      value: perf.reduce((s, r) => s + r.delayed, 0),
    },
  ].filter((d) => d.value > 0);

  const weeklyData = weekly.map((p) => ({
    day: new Date(p.day).toLocaleDateString(undefined, {
      day: '2-digit',
      month: 'short',
    }),
    Created: p.created,
    Completed: p.completed,
  }));

  return (
    <div className="space-y-5">
      <header className="flex items-center justify-between flex-wrap gap-3">
        <h1 className="text-2xl md:text-3xl font-display text-gov-green-dark">
          {t('nav.reports')}
        </h1>
        <a
          href={exportReportPdfUrl()}
          target="_blank"
          rel="noreferrer"
          className="btn-outline"
        >
          <Download size={16} />
          {t('reports.exportPdf')}
        </a>
      </header>

      <section className="grid lg:grid-cols-3 gap-4">
        <div className="card lg:col-span-2">
          <h2 className="font-medium mb-3">{t('reports.weekly')}</h2>
          <div className="h-56 -ml-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weeklyData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e6efe7" />
                <XAxis dataKey="day" tick={{ fontSize: 11 }} stroke="#6b7c6e" />
                <YAxis tick={{ fontSize: 11 }} stroke="#6b7c6e" allowDecimals={false} />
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
        </div>

        <div className="card flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-medium flex items-center gap-2">
              <Brain size={16} className="text-gov-green-dark" />
              {t('reports.summary')}
            </h2>
            <button
              onClick={handleRegen}
              disabled={busy}
              className="btn-ghost p-1 text-xs"
              title={t('reports.regenerate')}
            >
              <RefreshCw size={14} className={busy ? 'animate-spin' : ''} />
            </button>
          </div>
          <pre className="whitespace-pre-wrap text-sm leading-relaxed">
            {summary?.summary_text || '—'}
          </pre>
          {summary?.is_fallback && (
            <div className="mt-2 text-[11px] text-amber-700 bg-amber-50 rounded px-2 py-1">
              {t('reports.fallbackNotice')}
            </div>
          )}
        </div>
      </section>

      <section className="grid lg:grid-cols-3 gap-4">
        <div className="card lg:col-span-2">
          <h2 className="font-medium mb-3">{t('reports.performance')}</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-left text-gov-muted text-[11px] uppercase tracking-wider">
                <tr>
                  <th className="py-2">{t('reports.performanceCols.name')}</th>
                  <th>{t('reports.performanceCols.assigned')}</th>
                  <th>{t('reports.performanceCols.completed')}</th>
                  <th>{t('reports.performanceCols.delayed')}</th>
                  <th>{t('reports.performanceCols.pending')}</th>
                  <th>%</th>
                </tr>
              </thead>
              <tbody>
                {perf.map((r) => {
                  const pct = r.assigned
                    ? Math.round((r.completed / r.assigned) * 100)
                    : 0;
                  return (
                    <tr key={r.user_id} className="border-t border-gov-border">
                      <td className="py-2">{r.name}</td>
                      <td>{r.assigned}</td>
                      <td>{r.completed}</td>
                      <td>{r.delayed}</td>
                      <td>{r.pending}</td>
                      <td>
                        <div className="flex items-center gap-2">
                          <div className="w-20 h-1.5 rounded-full bg-gov-bg overflow-hidden">
                            <div
                              className="h-full bg-gov-green-mid"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                          <span className="text-xs text-gov-muted">{pct}%</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
                {perf.length === 0 && (
                  <tr>
                    <td colSpan={6} className="py-3 text-center text-gov-muted">
                      —
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-medium">{t('reports.completionRatio')}</h2>
            <span className="text-xs text-gov-muted">{completionRatio}%</span>
          </div>
          <div className="h-44">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={distribution.length ? distribution : [{ name: 'Empty', value: 1 }]}
                  innerRadius={48}
                  outerRadius={68}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {distribution.map((_, i) => (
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
          <ul className="text-xs text-gov-muted space-y-1 mt-2">
            {distribution.map((d, i) => (
              <li key={d.name} className="flex items-center gap-2">
                <span
                  className="w-2.5 h-2.5 rounded-full"
                  style={{ background: COLORS[i % COLORS.length] }}
                />
                {d.name}: {d.value}
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}
