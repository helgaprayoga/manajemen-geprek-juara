import { ShieldAlert } from "lucide-react";
import { Link } from "react-router-dom";

export function ForbiddenPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-bg p-6 text-center">
      <span className="grid h-14 w-14 place-items-center rounded-card bg-danger-soft text-danger-ink">
        <ShieldAlert className="h-7 w-7" />
      </span>
      <h1 className="mt-4 font-display text-2xl font-bold text-ink">Akses ditolak</h1>
      <p className="mt-1 max-w-sm text-sm text-muted">
        Akun Anda tidak memiliki izin untuk membuka halaman ini.
      </p>
      <Link
        to="/"
        className="mt-6 rounded-control bg-brand px-4 py-2 text-sm font-semibold text-white hover:bg-brand-strong"
      >
        Kembali ke dashboard
      </Link>
    </div>
  );
}
