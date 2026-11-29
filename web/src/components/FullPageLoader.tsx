import { Loader2 } from "lucide-react";

export function FullPageLoader({ label = "Memuat data..." }: { label?: string }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-bg text-muted">
      <Loader2 className="h-6 w-6 animate-spin text-brand" />
      <p className="text-sm">{label}</p>
    </div>
  );
}
