export function SkeletonCard() {
  return (
    <div className="card space-y-3">
      <div className="skeleton h-5 w-32" />
      <div className="skeleton h-4 w-full" />
      <div className="skeleton h-4 w-2/3" />
    </div>
  );
}

export function SkeletonRow() {
  return <div className="skeleton h-10 w-full rounded-lg" />;
}

export function SkeletonGrid({ n = 6 }) {
  return (
    <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: n }).map((_, i) => (
        <SkeletonCard key={i} />
      ))}
    </div>
  );
}
