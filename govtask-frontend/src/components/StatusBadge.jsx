import { useTranslation } from 'react-i18next';
import { Check, Clock, Loader2, Pause, X } from 'lucide-react';

const ICONS = {
  pending: Clock,
  in_progress: Loader2,
  completed: Check,
  delayed: Pause,
  cancelled: X,
};

export default function StatusBadge({ value }) {
  const { t } = useTranslation();
  const Icon = ICONS[value] || Clock;
  return (
    <span className={`badge-status-${value}`}>
      <Icon size={12} />
      {t(`task.statusLabels.${value}`)}
    </span>
  );
}
