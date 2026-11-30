import { useEffect, type HTMLAttributes, type ReactNode } from "react";
import { X } from "lucide-react";
import { createPortal } from "react-dom";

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
    const previousOverflow = document.body.style.overflow;
    const previousPaddingRight = document.body.style.paddingRight;
    const scrollbarWidth = window.innerWidth - document.documentElement.clientWidth;
    document.body.style.overflow = "hidden";
    if (scrollbarWidth > 0 && !CSS.supports("scrollbar-gutter: stable")) {
      document.body.style.paddingRight = `${scrollbarWidth}px`;
    }
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") onOpenChange(false);
    };
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = previousOverflow;
      document.body.style.paddingRight = previousPaddingRight;
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [onOpenChange, open]);

  if (!open) return null;
  return createPortal(
    <div className="gj-dialog fixed inset-0 z-[100] grid h-[100dvh] place-items-center overflow-y-auto p-4" role="presentation">
      <button
        type="button"
        aria-label="Tutup dialog"
        className="gj-dialog-backdrop absolute inset-0 bg-ink/55 backdrop-blur-md"
        onClick={() => onOpenChange(false)}
      />
      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="dialog-title"
        className="gj-dialog-panel relative z-10 max-h-[calc(100vh-2rem)] w-full max-w-lg overflow-y-auto rounded-card border border-border bg-surface p-5 shadow-[0_24px_80px_rgba(16,16,20,.22)]"
      >
        <div className="mb-4 flex items-center justify-between gap-4">
          <h2 id="dialog-title" className="font-display text-base font-semibold text-ink">{title}</h2>
          <button type="button" onClick={() => onOpenChange(false)} className="grid h-8 w-8 place-items-center rounded-control text-muted hover:bg-surface-2 hover:text-ink" aria-label="Tutup">
            <X className="h-4 w-4" />
          </button>
        </div>
        {children}
      </section>
    </div>,
    document.body,
  );
}

export function DialogFooter({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("mt-5 flex justify-end gap-2", className)} {...props} />;
}
