import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Bell,
  ChartBar,
  ChevronDown,
  FileBarChart2,
  LayoutDashboard,
  ListChecks,
  LogOut,
  PlusCircle,
  Search,
  Settings,
  Users,
  Leaf,
} from 'lucide-react';
import clsx from 'clsx';
import { useAuth } from '../store/auth.js';
import { ToastHost } from './Toast.jsx';
import CommandPalette from './CommandPalette.jsx';
import { listEmployees, listTasks } from '../api/client.js';

export default function Layout() {
  const { t, i18n } = useTranslation();
  const { user, logout } = useAuth();
  const location = useLocation();
  const [tasks, setTasks] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [profileOpen, setProfileOpen] = useState(false);

  const isDfo = user?.role === 'dfo' || user?.role === 'super_admin';

  useEffect(() => {
    if (!user) return;
    listTasks().then(setTasks).catch(() => null);
    if (isDfo) listEmployees().then(setEmployees).catch(() => null);
  }, [location.pathname, user]);

  // Close profile menu on outside click
  useEffect(() => {
    const close = () => setProfileOpen(false);
    if (profileOpen) {
      window.addEventListener('click', close);
      return () => window.removeEventListener('click', close);
    }
  }, [profileOpen]);

  const switchLang = (lang) => {
    i18n.changeLanguage(lang);
    document.documentElement.lang = lang;
  };

  const items = [
    { to: '/', icon: LayoutDashboard, label: t('nav.dashboard'), end: true },
    isDfo && { to: '/tasks/new', icon: PlusCircle, label: t('nav.createTask') },
    { to: '/tasks', icon: ListChecks, label: isDfo ? t('nav.tasks') : t('nav.myTasks') || t('nav.tasks') },
    isDfo && { to: '/employees', icon: Users, label: t('nav.employees') },
    isDfo && { to: '/reports', icon: FileBarChart2, label: t('nav.reports') },
    isDfo && { to: '/reports', icon: ChartBar, label: t('nav.analytics') || 'Analytics' },
    { to: '/settings', icon: Settings, label: t('nav.settings') },
  ].filter(Boolean);

  const triggerSearch = () => {
    const ev = new KeyboardEvent('keydown', { key: 'k', metaKey: true, bubbles: true });
    window.dispatchEvent(ev);
  };

  const initials = (user?.name || '?')
    .split(' ')
    .map((s) => s[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();

  return (
    <div className="min-h-screen bg-gov-bg">
      {/* TOP BAR — full-width dark green */}
      <header className="h-16 bg-gov-green-deepest text-emerald-50 flex items-center px-4 md:px-6 sticky top-0 z-30 shadow-sm">
        <div className="flex items-center gap-3 w-64 shrink-0">
          <span className="grid place-items-center w-9 h-9 rounded-full bg-emerald-500/20 ring-1 ring-emerald-200/30">
            <Leaf size={18} className="text-emerald-200" />
          </span>
          <div className="leading-tight">
            <div className="font-display tracking-wide text-base md:text-lg">
              FOREST ADMIN AI
            </div>
          </div>
        </div>

        <button
          type="button"
          onClick={triggerSearch}
          className="hidden sm:flex items-center gap-2 max-w-md flex-1 mx-4 rounded-full bg-white/10 hover:bg-white/15 px-4 py-2 text-sm text-emerald-100/80 transition"
        >
          <Search size={14} />
          <span>{t('nav.search')}</span>
        </button>

        <div className="ml-auto flex items-center gap-3 md:gap-4">
          <NavLink
            to="/notifications"
            className="relative grid place-items-center w-9 h-9 rounded-full hover:bg-white/10"
            aria-label="notifications"
          >
            <Bell size={16} />
            <span className="absolute top-2 right-2 h-2 w-2 rounded-full bg-sky-400" />
          </NavLink>

          <div className="relative">
            <button
              onClick={(e) => {
                e.stopPropagation();
                setProfileOpen((o) => !o);
              }}
              className="flex items-center gap-2 rounded-full pl-1 pr-2 py-1 hover:bg-white/10"
            >
              <span className="grid place-items-center w-8 h-8 rounded-full bg-emerald-500/30 ring-1 ring-emerald-200/40 text-xs font-semibold text-white">
                {initials}
              </span>
              <span className="hidden md:flex flex-col leading-tight text-left">
                <span className="text-sm font-medium">{user?.name?.split(' ')[0] || ''}</span>
                <span className="text-[10px] text-emerald-200/80">
                  {user?.role?.toUpperCase()}
                </span>
              </span>
              <ChevronDown size={14} className="text-emerald-100/70 hidden md:block" />
            </button>
            {profileOpen && (
              <div
                onClick={(e) => e.stopPropagation()}
                className="absolute right-0 top-full mt-2 w-56 rounded-xl bg-white text-gov-text shadow-card-hover ring-1 ring-gov-border overflow-hidden animate-fadeIn"
              >
                <div className="px-3 py-3 border-b border-gov-border">
                  <div className="text-sm font-medium">{user?.name}</div>
                  <div className="text-xs text-gov-muted">
                    {user?.role?.toUpperCase()} · {user?.division_code}
                  </div>
                </div>
                <NavLink
                  to="/settings"
                  onClick={() => setProfileOpen(false)}
                  className="block px-3 py-2 text-sm hover:bg-gov-green-soft"
                >
                  {t('nav.settings')}
                </NavLink>
                <button
                  onClick={logout}
                  className="w-full text-left px-3 py-2 text-sm text-red-700 hover:bg-red-50 flex items-center gap-2"
                >
                  <LogOut size={14} />
                  {t('common.logout')}
                </button>
              </div>
            )}
          </div>

          <div className="flex items-center rounded-full bg-white/10 ring-1 ring-white/20 overflow-hidden text-xs">
            {['en', 'hi'].map((l) => (
              <button
                key={l}
                onClick={() => switchLang(l)}
                className={clsx(
                  'px-2.5 py-1 transition',
                  i18n.language === l
                    ? 'bg-white text-gov-green-deepest font-semibold'
                    : 'hover:bg-white/10'
                )}
              >
                {l === 'en' ? 'EN' : 'हि'}
              </button>
            ))}
          </div>
        </div>
      </header>

      {/* BODY */}
      <div className="flex">
        <aside className="hidden md:flex md:w-64 shrink-0 flex-col bg-gov-green-deepest text-emerald-50 min-h-[calc(100vh-4rem)]">
          <nav className="flex-1 p-3 space-y-1">
            {items.map(({ to, icon: Icon, label, end }, idx) => (
              <NavLink
                key={`${to}-${idx}`}
                to={to}
                end={end}
                className={({ isActive }) =>
                  clsx(
                    'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition',
                    isActive
                      ? 'bg-white/10 text-white'
                      : 'text-emerald-100/80 hover:bg-white/5 hover:text-white'
                  )
                }
              >
                <Icon size={18} />
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>
          <div className="p-4 text-[11px] text-emerald-200/60">
            {user?.division_name} वन मंडल
          </div>
        </aside>

        <main className="flex-1 min-w-0">
          <div className="px-4 md:px-8 py-6 max-w-[1200px] w-full mx-auto">
            <Outlet />
          </div>
          <footer className="text-center text-xs text-gov-muted py-6">
            {t('app.footer')}
          </footer>
        </main>
      </div>

      <CommandPalette tasks={tasks} employees={employees} />
      <ToastHost />
    </div>
  );
}
