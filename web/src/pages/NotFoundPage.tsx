import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-bg p-6 text-center">
      <p className="font-display text-6xl font-extrabold text-brand">404</p>
      <h1 className="mt-2 font-display text-xl font-bold text-ink">Halaman tidak ditemukan</h1>
      <p className="mt-1 max-w-sm text-sm text-muted">
        Tautan yang Anda buka tidak tersedia atau sudah dipindahkan.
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
