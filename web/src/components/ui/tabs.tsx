import type { ReactNode } from "react";

export function Tabs({ children }: { children: ReactNode }) {
  return <div>{children}</div>;
}

export function TabsList({ children }: { children: ReactNode }) {
  return <div className="inline-flex gap-1 rounded-control border border-border bg-surface-2 p-1">{children}</div>;
}

export function TabsTrigger({
  active,
  onClick,
  children,
}: {
  active?: boolean;
  onClick?: () => void;
  children: ReactNode;
}) {
  return (
    <button type="button" onClick={onClick} className={active ? "rounded-[6px] bg-surface px-3 py-1.5 text-xs font-semibold text-ink shadow-sm" : "rounded-[6px] px-3 py-1.5 text-xs font-semibold text-muted hover:text-ink"} aria-pressed={active}>
      {children}
    </button>
  );
}
