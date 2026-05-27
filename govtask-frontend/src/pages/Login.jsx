import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Leaf, Mail, Phone, ShieldCheck } from 'lucide-react';
import { fetchMe, loginEmail, startPhone, verifyPhone } from '../api/client.js';
import { useAuth } from '../store/auth.js';
import { useToast } from '../components/Toast.jsx';
import clsx from 'clsx';

export default function Login() {
  const [tab, setTab] = useState('email');
  const { setTokens, setUser } = useAuth();
  const navigate = useNavigate();
  const { t, i18n } = useTranslation();
  const toast = useToast();

  const [email, setEmail] = useState('dfo@kawardha.gov.in');
  const [password, setPassword] = useState('dfo-demo!');
  const [phone, setPhone] = useState('+919999900001');
  const [otp, setOtp] = useState('');
  const [devOtp, setDevOtp] = useState(null);
  const [busy, setBusy] = useState(false);

  const finalize = async (data) => {
    setTokens(data.access_token, data.refresh_token);
    const me = await fetchMe();
    setUser(me);
    navigate('/');
  };

  const handleEmail = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      const data = await loginEmail(email, password);
      await finalize(data);
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Login failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleStartPhone = async () => {
    setBusy(true);
    try {
      const r = await startPhone(phone);
      setDevOtp(r.dev_otp || null);
      toast.show(t('login.sendOtp') + ' ✓', 'success');
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleVerifyPhone = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      const data = await verifyPhone(phone, otp);
      await finalize(data);
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Invalid OTP', 'error');
    } finally {
      setBusy(false);
    }
  };

  const switchLang = (l) => i18n.changeLanguage(l);

  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      <div className="hidden md:flex flex-col justify-between bg-gov-green-deepest text-white p-10 md:w-[42%] relative overflow-hidden">
        <div
          aria-hidden
          className="absolute -top-32 -right-32 w-96 h-96 rounded-full bg-emerald-500/20 blur-3xl"
        />
        <div
          aria-hidden
          className="absolute -bottom-24 -left-24 w-96 h-96 rounded-full bg-emerald-300/10 blur-3xl"
        />
        <div className="relative">
          <div className="flex items-center gap-3">
            <span className="grid place-items-center w-12 h-12 rounded-2xl bg-emerald-500/20 ring-1 ring-emerald-200/30">
              <Leaf size={22} className="text-emerald-200" />
            </span>
            <div>
              <div className="font-display text-3xl">{t('app.title')}</div>
              <div className="text-emerald-200/80 text-sm">{t('app.tagline')}</div>
            </div>
          </div>
          <p className="mt-12 text-2xl leading-snug max-w-md">
            {t('app.subtitle')}
          </p>
          <ul className="mt-8 space-y-3 text-sm text-emerald-100/90 max-w-sm">
            <li className="flex items-start gap-2">
              <ShieldCheck size={18} className="mt-0.5 text-emerald-300" />
              JWT-secured, role-based access (DFO, Range, Beat, Guard)
            </li>
            <li className="flex items-start gap-2">
              <ShieldCheck size={18} className="mt-0.5 text-emerald-300" />
              Hindi-first UI, AI letter generation, voice tasks
            </li>
            <li className="flex items-start gap-2">
              <ShieldCheck size={18} className="mt-0.5 text-emerald-300" />
              SMS / WhatsApp delivery, government-format PDFs
            </li>
          </ul>
        </div>
        <div className="text-xs text-emerald-200/70 relative">
          {t('app.footer')}
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center p-6">
        <div className="card max-w-md w-full">
          <div className="flex justify-end gap-1 mb-3">
            {['hi', 'en'].map((l) => (
              <button
                key={l}
                onClick={() => switchLang(l)}
                className={clsx(
                  'px-2 py-0.5 rounded text-xs',
                  i18n.language === l
                    ? 'bg-gov-green-dark text-white'
                    : 'border border-gov-border text-gov-text'
                )}
              >
                {l === 'hi' ? 'हिन्दी' : 'EN'}
              </button>
            ))}
          </div>

          <div className="text-center mb-6 md:hidden">
            <div className="font-display text-2xl text-gov-green-dark">🌿 {t('app.title')}</div>
            <div className="text-xs text-gov-muted">{t('app.tagline')}</div>
          </div>

          <div className="grid grid-cols-2 rounded-lg bg-gov-bg p-1 mb-4 text-sm">
            <button
              type="button"
              onClick={() => setTab('email')}
              className={clsx(
                'flex items-center justify-center gap-2 py-2 rounded-md font-medium transition',
                tab === 'email' ? 'bg-gov-surface text-gov-green-dark shadow-sm' : 'text-gov-muted'
              )}
            >
              <Mail size={14} /> {t('login.tabEmail')}
            </button>
            <button
              type="button"
              onClick={() => setTab('phone')}
              className={clsx(
                'flex items-center justify-center gap-2 py-2 rounded-md font-medium transition',
                tab === 'phone' ? 'bg-gov-surface text-gov-green-dark shadow-sm' : 'text-gov-muted'
              )}
            >
              <Phone size={14} /> {t('login.tabPhone')}
            </button>
          </div>

          {tab === 'email' ? (
            <form onSubmit={handleEmail} className="space-y-3">
              <div>
                <label className="label">{t('login.email')}</label>
                <input
                  type="email"
                  className="input mt-1"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="label">{t('login.password')}</label>
                <input
                  type="password"
                  className="input mt-1"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
              <button disabled={busy} className="btn-primary w-full">
                {busy ? '…' : t('login.submit')}
              </button>
            </form>
          ) : (
            <form onSubmit={handleVerifyPhone} className="space-y-3">
              <div>
                <label className="label">{t('login.phone')}</label>
                <input
                  className="input mt-1"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder={t('login.phoneHint')}
                />
              </div>
              <button
                type="button"
                onClick={handleStartPhone}
                disabled={busy}
                className="btn-outline w-full"
              >
                {t('login.sendOtp')}
              </button>
              {devOtp && (
                <div className="text-xs text-emerald-700 bg-emerald-50 ring-1 ring-emerald-200 px-3 py-1.5 rounded">
                  {t('login.devOtpInfo', { otp: devOtp })}
                </div>
              )}
              <div>
                <label className="label">{t('login.otp')}</label>
                <input
                  className="input mt-1 font-mono tracking-[0.5em] text-center"
                  value={otp}
                  onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
                  inputMode="numeric"
                  maxLength={6}
                />
              </div>
              <button disabled={busy || !otp} className="btn-primary w-full">
                {t('login.verifyOtp')}
              </button>
            </form>
          )}

          <div className="mt-5 rounded-lg bg-gov-green-soft/60 ring-1 ring-emerald-200 p-3 text-xs text-gov-text">
            <div className="font-medium mb-1">{t('login.demoBox')}</div>
            <div>{t('login.demoDfo')}</div>
            <div>{t('login.demoEmployee')}</div>
          </div>
        </div>
      </div>
    </div>
  );
}
