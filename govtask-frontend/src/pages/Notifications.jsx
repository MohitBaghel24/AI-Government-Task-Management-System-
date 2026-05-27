import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Bell, MessageCircle, MessageSquare } from 'lucide-react';
import {
  listMyNotifications,
  listNotificationLog,
} from '../api/client.js';
import { SkeletonCard } from '../components/Skeleton.jsx';
import { useAuth } from '../store/auth.js';

const ICONS = {
  sms: MessageSquare,
  whatsapp: MessageCircle,
  push: Bell,
};

export default function Notifications() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const isDfo = user?.role === 'dfo' || user?.role === 'super_admin';
  const [items, setItems] = useState(null);

  useEffect(() => {
    (isDfo ? listNotificationLog() : listMyNotifications()).then(setItems);
  }, [isDfo]);

  return (
    <div className="space-y-4">
      <header>
        <h1 className="text-2xl md:text-3xl font-display text-gov-green-dark">
          {t('nav.notifications')}
        </h1>
        <p className="text-sm text-gov-muted">
          {items ? `${items.length}` : '…'}
        </p>
      </header>

      {!items ? (
        <div className="space-y-3">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      ) : items.length === 0 ? (
        <div className="card text-center text-gov-muted py-12">No notifications yet</div>
      ) : (
        <ul className="space-y-2">
          {items.map((n) => {
            const Icon = ICONS[n.channel] || Bell;
            const tone =
              n.status === 'sent'
                ? 'bg-emerald-50 text-emerald-800 ring-emerald-200'
                : n.status === 'failed'
                ? 'bg-red-50 text-red-800 ring-red-200'
                : 'bg-amber-50 text-amber-800 ring-amber-200';
            return (
              <li key={n.id} className="card text-sm">
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <span className="font-mono text-[11px] text-gov-muted">
                    {n.kind}
                  </span>
                  <span className={`badge ring-1 ${tone}`}>
                    <Icon size={12} />
                    {n.channel} · {n.status}
                  </span>
                </div>
                <pre className="whitespace-pre-wrap mt-2 text-sm">{n.message}</pre>
                {n.failure_reason && (
                  <div className="text-xs text-red-700 mt-1">
                    {n.failure_reason}
                  </div>
                )}
                <div className="text-[11px] text-gov-muted mt-1 flex items-center justify-between">
                  <span>{new Date(n.sent_at).toLocaleString()}</span>
                  {n.attempt_count > 1 && (
                    <span>retries: {n.attempt_count - 1}</span>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
