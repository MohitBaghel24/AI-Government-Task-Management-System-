import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Info, Save } from 'lucide-react';
import { updateProfile } from '../api/client.js';
import { useAuth } from '../store/auth.js';
import { useToast } from '../components/Toast.jsx';

export default function SettingsPage() {
  const { t, i18n } = useTranslation();
  const { user, setUser } = useAuth();
  const toast = useToast();
  const [name, setName] = useState(user?.name || '');
  const [lang, setLang] = useState(user?.preferred_language || 'hi');
  const [busy, setBusy] = useState(false);

  const save = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      const updated = await updateProfile({ name, preferred_language: lang });
      setUser(updated);
      i18n.changeLanguage(lang);
      toast.show(t('common.success'), 'success');
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-5 max-w-2xl">
      <header>
        <h1 className="text-2xl md:text-3xl font-display text-gov-green-dark">
          {t('settings.title')}
        </h1>
        <p className="text-sm text-gov-muted">
          {user?.role?.toUpperCase()} · {user?.division_code}
        </p>
      </header>

      <form onSubmit={save} className="card space-y-3">
        <h2 className="font-medium">{t('settings.profile')}</h2>
        <div>
          <label className="label">{t('settings.name')}</label>
          <input
            className="input mt-1"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
        </div>
        <div className="grid md:grid-cols-2 gap-3">
          <div>
            <label className="label">{t('login.email')}</label>
            <input className="input mt-1" value={user?.email || '—'} disabled />
          </div>
          <div>
            <label className="label">{t('login.phone')}</label>
            <input className="input mt-1" value={user?.phone || '—'} disabled />
          </div>
        </div>
        <div>
          <label className="label">{t('settings.language')}</label>
          <select
            className="input mt-1"
            value={lang}
            onChange={(e) => setLang(e.target.value)}
          >
            <option value="hi">हिन्दी</option>
            <option value="en">English</option>
          </select>
        </div>
        <div className="flex justify-end pt-2">
          <button disabled={busy} className="btn-primary">
            <Save size={14} />
            {t('settings.save')}
          </button>
        </div>
      </form>

      <div className="card flex gap-3 items-start text-sm">
        <Info size={18} className="text-emerald-700 mt-0.5" />
        <div>
          <div className="font-medium">{t('settings.demo')}</div>
          <p className="text-gov-muted text-xs leading-relaxed mt-0.5">
            {t('settings.demoText')}
          </p>
        </div>
      </div>
    </div>
  );
}
