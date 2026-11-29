import {
  ArrowUpRight,
  Check,
  Eye,
  EyeOff,
  Loader2,
  LockKeyhole,
  Mail,
  ShieldCheck,
  Store,
  TrendingUp,
} from "lucide-react";
import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth";

const DEMO_ACCOUNTS = [
  {
    label: "Owner",
    email: "owner@geprekjuara.test",
    description: "Akses penuh",
  },
  {
    label: "Area Manager",
    email: "area.manager@geprekjuara.test",
    description: "Area Jakarta",
  },
  {
    label: "Kasir",
    email: "kasir@geprekjuara.test",
    description: "Cabang Kemang",
  },
];

export function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("owner@geprekjuara.test");
  const [password, setPassword] = useState("Geprek123!");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/", { replace: true });
    } catch (err) {
      if (err instanceof ApiError) setError(err.message);
      else if (err instanceof Error) setError(err.message);
      else setError("Gagal masuk. Coba lagi.");
    } finally {
      setSubmitting(false);
    }
  }

  function fillDemo(demoEmail: string) {
    setEmail(demoEmail);
    setPassword("Geprek123!");
    setError(null);
  }

  return (
    <div className="grid min-h-screen bg-bg lg:grid-cols-[1.05fr_1fr]">
      <section className="hidden flex-col justify-between border-r border-border bg-surface p-10 lg:flex xl:p-14">
        <div>
          <div className="flex items-center gap-3">
            <span className="grid h-11 w-11 place-items-center rounded-[13px] bg-brand font-display text-sm font-extrabold text-white">
              GJ
            </span>
            <div>
              <p className="font-display text-lg font-bold leading-tight text-ink">Geprek Juara</p>
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-muted">
                Manajemen
              </p>
            </div>
          </div>

          <h1 className="mt-14 max-w-lg font-display text-4xl font-extrabold leading-[1.1] text-ink xl:text-[2.75rem]">
            Operasional cabang, rapi dalam satu layar.
          </h1>
          <p className="mt-4 max-w-md text-sm leading-relaxed text-muted">
            Pantau penjualan, stok, approval, dan keputusan strategis dari satu workspace yang
            terhubung ke seluruh sistem.
          </p>

          <div className="mt-10 space-y-4">
            {[
              {
                icon: TrendingUp,
                title: "Keputusan berbasis data",
                text: "DSS dan EIS merangkum sinyal penting dari 7 database.",
              },
              {
                icon: Store,
                title: "Kontrol per cabang",
                text: "Cakupan akses area, cabang, dan gudang mengikuti peran.",
              },
              {
                icon: ShieldCheck,
                title: "Jejak audit jelas",
                text: "Setiap aksi penting tercatat dan event diproses idempoten.",
              },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.title} className="flex gap-3">
                  <span className="grid h-9 w-9 shrink-0 place-items-center rounded-control border border-border bg-surface-2 text-brand">
                    <Icon className="h-[18px] w-[18px]" />
                  </span>
                  <div>
                    <p className="text-sm font-semibold text-ink">{item.title}</p>
                    <p className="mt-0.5 text-xs leading-relaxed text-muted">{item.text}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="grid grid-cols-3 gap-3">
          {[
            { value: "3", label: "Cabang aktif" },
            { value: "7", label: "Database" },
            { value: "1", label: "Sumber kebenaran" },
          ].map((stat) => (
            <div key={stat.label} className="rounded-card border border-border bg-surface-2 p-4">
              <p className="font-display text-2xl font-bold text-ink">{stat.value}</p>
              <p className="mt-0.5 text-[11px] font-medium text-muted">{stat.label}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="flex items-center justify-center p-5 sm:p-8">
        <div className="w-full max-w-md">
          <div className="mb-8 flex items-center gap-3 lg:hidden">
            <span className="grid h-10 w-10 place-items-center rounded-[12px] bg-brand font-display text-sm font-extrabold text-white">
              GJ
            </span>
            <div>
              <p className="font-display text-base font-bold leading-tight text-ink">Geprek Juara</p>
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-muted">
                Manajemen
              </p>
            </div>
          </div>

          <div className="rounded-card border border-border bg-surface p-6 shadow-card sm:p-8">
            <div className="flex items-start justify-between gap-4">
              <div>
                <h2 className="font-display text-2xl font-bold text-ink">Masuk ke workspace</h2>
                <p className="mt-1 text-sm text-muted">Gunakan akun staf Geprek Juara.</p>
              </div>
              <span className="grid h-10 w-10 place-items-center rounded-control bg-brand-soft text-brand">
                <LockKeyhole className="h-5 w-5" />
              </span>
            </div>

            <form onSubmit={onSubmit} className="mt-7 space-y-4">
              <div>
                <label htmlFor="email" className="mb-1.5 block text-xs font-semibold text-ink-2">
                  Email
                </label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" />
                  <Input
                    id="email"
                    type="email"
                    autoComplete="username"
                    required
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    className="pl-9"
                    placeholder="nama@geprekjuara.test"
                  />
                </div>
              </div>

              <div>
                <label
                  htmlFor="password"
                  className="mb-1.5 block text-xs font-semibold text-ink-2"
                >
                  Password
                </label>
                <div className="relative">
                  <LockKeyhole className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" />
                  <Input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    autoComplete="current-password"
                    required
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    className="pl-9 pr-10"
                    placeholder="••••••••"
                  />
                  <button
                    type="button"
                    aria-label={showPassword ? "Sembunyikan password" : "Tampilkan password"}
                    onClick={() => setShowPassword((value) => !value)}
                    className="absolute right-1.5 top-1/2 grid h-7 w-7 -translate-y-1/2 place-items-center rounded-control text-muted hover:bg-surface-2 hover:text-ink"
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              {error && (
                <div
                  role="alert"
                  className="rounded-control border border-red-200 bg-danger-soft px-3 py-2 text-sm text-danger-ink"
                >
                  {error}
                </div>
              )}

              <Button type="submit" className="w-full" disabled={submitting}>
                {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                {submitting ? "Memeriksa..." : "Masuk"}
              </Button>
            </form>

            <div className="mt-7 border-t border-border pt-5">
              <div className="flex items-center justify-between">
                <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-muted">
                  Akun demo
                </p>
                <span className="text-[10px] text-muted-2">Password: Geprek123!</span>
              </div>
              <div className="mt-2 space-y-2">
                {DEMO_ACCOUNTS.map((demo) => (
                  <button
                    key={demo.email}
                    type="button"
                    onClick={() => fillDemo(demo.email)}
                    className="flex w-full items-center justify-between gap-3 rounded-control border border-border px-3 py-2 text-left transition-colors hover:border-border-strong hover:bg-surface-2"
                  >
                    <span className="min-w-0">
                      <span className="block text-sm font-semibold text-ink">{demo.label}</span>
                      <span className="block truncate text-[11px] text-muted">{demo.email}</span>
                    </span>
                    <span className="flex items-center gap-1 whitespace-nowrap text-[11px] text-muted">
                      {demo.description}
                      <ArrowUpRight className="h-3.5 w-3.5" />
                    </span>
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="mt-6 flex items-center justify-center gap-1.5 text-[11px] text-muted">
            <Check className="h-3.5 w-3.5 text-chart-green" />
            Fondasi Phase 0 · v0.1.0
          </div>
        </div>
      </section>
    </div>
  );
}
