import { Construction } from "lucide-react";

export function PlaceholderPage({
  title,
  description,
}: {
  title: string;
  description?: string;
}) {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center rounded-card border border-dashed border-border-strong bg-surface-2 p-10 text-center">
      <span className="grid h-12 w-12 place-items-center rounded-card bg-brand-soft text-brand">
        <Construction className="h-6 w-6" />
      </span>
      <h1 className="mt-4 font-display text-xl font-bold text-ink">{title}</h1>
      <p className="mt-1 max-w-md text-sm leading-relaxed text-muted">
        {description ??
          "Modul ini akan diisi pada fase berikutnya. Fondasi navigasi, autentikasi, dan desain sudah siap."}
      </p>
    </div>
  );
}
