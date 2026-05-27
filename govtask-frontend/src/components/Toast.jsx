import { create } from 'zustand';
import { CheckCircle2, Info, XCircle } from 'lucide-react';

export const useToast = create((set) => ({
  message: null,
  variant: 'info',
  show: (message, variant = 'info') => {
    set({ message, variant });
    setTimeout(() => set({ message: null }), 4000);
  },
  hide: () => set({ message: null }),
}));

export function ToastHost() {
  const { message, variant } = useToast();
  if (!message) return null;
  const tone =
    variant === 'error'
      ? 'bg-red-600 text-white'
      : variant === 'success'
      ? 'bg-emerald-600 text-white'
      : 'bg-gov-green-dark text-white';
  const Icon = variant === 'error' ? XCircle : variant === 'success' ? CheckCircle2 : Info;
  return (
    <div className="fixed bottom-6 right-6 z-50 animate-fadeIn">
      <div className={`flex items-center gap-2 rounded-xl shadow-card-hover px-4 py-3 ${tone}`}>
        <Icon size={18} />
        <span className="text-sm">{message}</span>
      </div>
    </div>
  );
}
