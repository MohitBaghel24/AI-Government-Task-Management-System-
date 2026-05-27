import { useEffect, useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Mail, Phone, Plus, Search, UserMinus } from 'lucide-react';
import {
  addEmployee,
  deactivateEmployee,
  listEmployees,
} from '../api/client.js';
import { useToast } from '../components/Toast.jsx';
import Modal from '../components/Modal.jsx';

const empty = { name: '', designation: '', phone: '', preferred_language: 'hi' };

export default function Employees() {
  const { t } = useTranslation();
  const toast = useToast();
  const [employees, setEmployees] = useState([]);
  const [draft, setDraft] = useState(empty);
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState('');

  const refresh = () => listEmployees().then(setEmployees);
  useEffect(() => {
    refresh();
  }, []);

  const filtered = useMemo(
    () =>
      employees.filter((e) =>
        `${e.name} ${e.phone} ${e.designation || ''}`
          .toLowerCase()
          .includes(q.toLowerCase())
      ),
    [employees, q]
  );

  const handleAdd = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      await addEmployee(draft);
      setDraft(empty);
      setOpen(false);
      await refresh();
      toast.show(t('common.success'), 'success');
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleDeactivate = async (id) => {
    if (!confirm('Deactivate?')) return;
    await deactivateEmployee(id);
    await refresh();
  };

  return (
    <div className="space-y-5">
      <header className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl md:text-3xl font-display text-gov-green-dark">
            {t('employees.title')}
          </h1>
          <p className="text-sm text-gov-muted">
            {filtered.length} / {employees.length}
          </p>
        </div>
        <button onClick={() => setOpen(true)} className="btn-primary">
          <Plus size={16} />
          {t('employees.add')}
        </button>
      </header>

      <div className="card flex flex-wrap items-center gap-3">
        <div className="pill-input flex-1 min-w-[200px]">
          <Search size={14} className="text-gov-muted" />
          <input
            className="bg-transparent text-sm focus:outline-none w-full"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={t('employees.searchPlaceholder')}
          />
        </div>
      </div>

      <ul className="grid gap-3 md:grid-cols-2">
        {filtered.map((emp) => (
          <li key={emp.id} className="card card-hover flex items-center gap-3">
            <div
              className={`grid place-items-center w-11 h-11 rounded-full font-medium text-sm ${
                emp.is_active
                  ? 'bg-gov-green-soft text-gov-green-dark'
                  : 'bg-stone-200 text-stone-600'
              }`}
            >
              {emp.name
                .split(' ')
                .map((s) => s[0])
                .slice(0, 2)
                .join('')
                .toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <div className="font-medium truncate">
                {emp.name}{' '}
                {!emp.is_active && (
                  <span className="badge bg-stone-100 text-stone-600 ml-2">
                    {t('employees.inactive')}
                  </span>
                )}
              </div>
              <div className="text-xs text-gov-muted">{emp.designation}</div>
              <div className="text-xs text-gov-muted flex flex-wrap gap-3 mt-1">
                {emp.phone && (
                  <span className="flex items-center gap-1">
                    <Phone size={12} />
                    {emp.phone}
                  </span>
                )}
                {emp.email && (
                  <span className="flex items-center gap-1">
                    <Mail size={12} />
                    {emp.email}
                  </span>
                )}
              </div>
            </div>
            {emp.is_active && (
              <button
                onClick={() => handleDeactivate(emp.id)}
                className="btn-ghost text-xs text-red-700"
                title={t('employees.deactivate')}
              >
                <UserMinus size={14} />
              </button>
            )}
          </li>
        ))}
        {filtered.length === 0 && (
          <li className="text-gov-muted text-sm col-span-full text-center py-6">—</li>
        )}
      </ul>

      <Modal open={open} onClose={() => setOpen(false)} title={t('employees.add')}>
        <form onSubmit={handleAdd} className="space-y-3">
          <div>
            <label className="label">{t('employees.name')}</label>
            <input
              required
              className="input mt-1"
              value={draft.name}
              onChange={(e) => setDraft({ ...draft, name: e.target.value })}
            />
          </div>
          <div>
            <label className="label">{t('employees.designation')}</label>
            <input
              required
              className="input mt-1"
              value={draft.designation}
              onChange={(e) => setDraft({ ...draft, designation: e.target.value })}
              placeholder="Forest Guard, Beat Officer…"
            />
          </div>
          <div>
            <label className="label">{t('employees.phone')}</label>
            <input
              required
              className="input mt-1"
              value={draft.phone}
              onChange={(e) => setDraft({ ...draft, phone: e.target.value })}
              placeholder="+91…"
            />
          </div>
          <div>
            <label className="label">{t('employees.language')}</label>
            <select
              className="input mt-1"
              value={draft.preferred_language}
              onChange={(e) =>
                setDraft({ ...draft, preferred_language: e.target.value })
              }
            >
              <option value="hi">हिन्दी</option>
              <option value="en">English</option>
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="btn-outline"
            >
              {t('common.cancel')}
            </button>
            <button disabled={busy} className="btn-primary">
              {t('employees.add')}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
