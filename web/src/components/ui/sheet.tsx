import { useEffect, type ReactNode } from "react";

export function Sheet({
  open,
  onOpenChange,
  title,
  children,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title: string;
  children: ReactNode;
}) {
  useEffect(() => {
    if (!open) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") onOpenChange(false);
    };
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [onOpenChange, open]);

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50" role="presentation">
      <button type="button" aria-label="Tutup panel" className="absolute inset-0 bg-ink/30" onClick={() => onOpenChange(false)} />
      <aside role="dialog" aria-modal="true" aria-labelledby="sheet-title" className="absolute inset-y-0 right-0 w-full max-w-md border-l border-border bg-surface p-5 shadow-card">
        <div className="mb-5 flex items-center justify-between gap-4">
          <h2 id="sheet-title" className="font-display text-base font-semibold text-ink">{title}</h2>
          <button type="button" onClick={() => onOpenChange(false)} className="rounded-control px-2 py-1 text-muted hover:bg-surface-2" aria-label="Tutup">x</button>
        </div>
        {children}
      </aside>
    </div>
  );
}
