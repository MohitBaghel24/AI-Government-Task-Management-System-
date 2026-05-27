/**
 * Premium stat card matching the reference design — icon badge in
 * the top-left corner, big number underneath, small label at the bottom.
 */

const ACCENTS = {
  blue: 'bg-sky-100 text-sky-600',
  amber: 'bg-amber-100 text-amber-600',
  green: 'bg-emerald-100 text-emerald-600',
  red: 'bg-red-100 text-red-600',
  orange: 'bg-orange-100 text-orange-600',
  violet: 'bg-violet-100 text-violet-600',
};

export default function StatCard({ label, value, icon: Icon, accent = 'blue' }) {
  return (
    <div className="card card-hover py-4 flex flex-col gap-2 min-h-[140px]">
      <div className={`grid place-items-center w-10 h-10 rounded-xl ${ACCENTS[accent] || ACCENTS.blue}`}>
        {Icon && <Icon size={20} />}
      </div>
      <div className="text-3xl md:text-4xl font-bold tracking-tight text-gov-text leading-none mt-1">
        {value}
      </div>
      <div className="text-sm font-medium text-gov-muted">{label}</div>
    </div>
  );
}
