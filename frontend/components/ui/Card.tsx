export function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <div className={`bg-surface border border-edge rounded-2xl p-5 ${className}`}>
      {children}
    </div>
  );
}
