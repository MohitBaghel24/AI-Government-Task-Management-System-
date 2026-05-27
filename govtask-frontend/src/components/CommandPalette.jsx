import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search } from 'lucide-react';
import { useTranslation } from 'react-i18next';

export default function CommandPalette({ tasks, employees }) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState('');
  const navigate = useNavigate();
  const { t } = useTranslation();

  useEffect(() => {
    const handler = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setOpen((o) => !o);
      }
      if (e.key === 'Escape') setOpen(false);
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, []);

  if (!open) return null;

  const matches = (text, query) =>
    text?.toLowerCase().includes(query.toLowerCase());

  const taskMatches = tasks
    .filter((tt) => matches(tt.title, q) || matches(tt.task_id, q))
    .slice(0, 6);
  const empMatches = employees
    .filter((e) => matches(e.name, q) || matches(e.phone, q))
    .slice(0, 4);

  return (
    <div
      onClick={() => setOpen(false)}
      className="fixed inset-0 z-50 grid place-items-start pt-[10vh] bg-black/40 px-4 animate-fadeIn"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-xl rounded-2xl bg-gov-surface shadow-card-hover overflow-hidden"
      >
        <div className="flex items-center gap-2 border-b border-gov-border px-3 py-2">
          <Search size={16} className="text-gov-muted" />
          <input
            autoFocus
            placeholder={t('nav.search')}
            value={q}
            onChange={(e) => setQ(e.target.value)}
            className="flex-1 bg-transparent text-sm focus:outline-none"
          />
          <kbd className="text-[10px] text-gov-muted border border-gov-border rounded px-1">Esc</kbd>
        </div>
        <div className="max-h-[50vh] overflow-y-auto">
          {taskMatches.length > 0 && (
            <div className="p-2">
              <div className="px-2 py-1 text-[11px] uppercase tracking-wider text-gov-muted">
                Tasks
              </div>
              {taskMatches.map((tt) => (
                <button
                  key={tt.id}
                  onClick={() => {
                    navigate(`/tasks/${tt.id}`);
                    setOpen(false);
                  }}
                  className="w-full text-left px-2 py-2 rounded-lg hover:bg-gov-green-soft flex items-center gap-3"
                >
                  <span className="font-mono text-xs text-gov-muted">{tt.task_id}</span>
                  <span className="text-sm">{tt.title}</span>
                </button>
              ))}
            </div>
          )}
          {empMatches.length > 0 && (
            <div className="p-2">
              <div className="px-2 py-1 text-[11px] uppercase tracking-wider text-gov-muted">
                Employees
              </div>
              {empMatches.map((e) => (
                <button
                  key={e.id}
                  onClick={() => {
                    navigate('/employees');
                    setOpen(false);
                  }}
                  className="w-full text-left px-2 py-2 rounded-lg hover:bg-gov-green-soft flex items-center gap-3"
                >
                  <span className="text-sm">{e.name}</span>
                  <span className="text-xs text-gov-muted">{e.designation}</span>
                </button>
              ))}
            </div>
          )}
          {q && taskMatches.length === 0 && empMatches.length === 0 && (
            <div className="px-4 py-6 text-center text-sm text-gov-muted">No matches</div>
          )}
        </div>
      </div>
    </div>
  );
}
