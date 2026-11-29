import type { ReactNode } from "react";

export function DataTable({ children }: { children: ReactNode }) {
  return <div className="overflow-x-auto rounded-card border border-border"><table className="w-full min-w-[640px] text-sm">{children}</table></div>;
}

export function DataTableEmpty({ colSpan, children }: { colSpan: number; children: ReactNode }) {
  return <tr><td colSpan={colSpan} className="py-10 text-center text-sm text-muted">{children}</td></tr>;
}
