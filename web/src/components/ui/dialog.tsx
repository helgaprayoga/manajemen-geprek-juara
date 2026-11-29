import { useEffect, type HTMLAttributes, type ReactNode } from "react";

import { cn } from "@/lib/utils";

export function Dialog({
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
    <div className="fixed inset-0 z-50 grid place-items-center p-4" role="presentation">
      <button
        type="button"
        aria-label="Tutup dialog"
        className="absolute inset-0 bg-ink/30"
        onClick={() => onOpenChange(false)}
      />
      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="dialog-title"
        className="relative z-10 w-full max-w-lg rounded-card border border-border bg-surface p-5 shadow-card"
      >
        <div className="mb-4 flex items-center justify-between gap-4">
          <h2 id="dialog-title" className="font-display text-base font-semibold text-ink">{title}</h2>
          <button type="button" onClick={() => onOpenChange(false)} className="rounded-control px-2 py-1 text-muted hover:bg-surface-2" aria-label="Tutup">
            x
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}

export function DialogFooter({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("mt-5 flex justify-end gap-2", className)} {...props} />;
}
