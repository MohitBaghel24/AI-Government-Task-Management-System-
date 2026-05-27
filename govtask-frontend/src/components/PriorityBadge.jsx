import { Flag, Flame } from 'lucide-react';

const map = {
  low: { cls: 'badge-low', icon: Flag },
  medium: { cls: 'badge-medium', icon: Flag },
  high: { cls: 'badge-high', icon: Flame },
  urgent: { cls: 'badge-urgent', icon: Flame },
};

export default function PriorityBadge({ value }) {
  const cfg = map[value] || { cls: 'badge', icon: Flag };
  const Icon = cfg.icon;
  return (
    <span className={cfg.cls}>
      <Icon size={12} />
      {value?.toUpperCase()}
    </span>
  );
}
