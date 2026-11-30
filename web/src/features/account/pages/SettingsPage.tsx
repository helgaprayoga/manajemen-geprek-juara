import { Bell, CheckCircle2, MonitorCog, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/lib/auth";

function Toggle({
  checked,
  onChange,
  label,
  description,
}: {
  checked: boolean;
  onChange: (value: boolean) => void;
  label: string;
  description: string;
}) {
  return (
    <button
      type="button"
      onClick={() => onChange(!checked)}
      className="flex w-full items-center justify-between gap-4 rounded-control border border-border p-3 text-left hover:bg-surface-2"
    >
      <span>
        <span className="block text-sm font-semibold text-ink">{label}</span>
        <span className="mt-1 block text-xs leading-5 text-muted">{description}</span>
      </span>
      <span
        className={`relative h-6 w-11 shrink-0 rounded-pill transition-colors ${checked ? "bg-brand" : "bg-border-strong"}`}
      >
        <span
          className={`absolute top-1 h-4 w-4 rounded-full bg-white transition-transform ${checked ? "translate-x-6" : "translate-x-1"}`}
        />
      </span>
    </button>
  );
}

export function SettingsPage() {
  const { user } = useAuth();
  const [notifications, setNotifications] = useState(true);
  const [digest, setDigest] = useState(false);
  const [compact, setCompact] = useState(false);
  const [notice, setNotice] = useState(false);

  return (
    <div className="space-y-6">
      <header>
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">
          Akun dan preferensi
        </p>
        <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Pengaturan</h1>
        <p className="mt-2 text-sm text-muted">
          Atur pengalaman kerja untuk akun {user?.full_name ?? "Anda"}.
        </p>
      </header>
      {notice && (
        <div className="flex items-center gap-2 rounded-control border border-success-ink/20 bg-success-soft px-4 py-3 text-sm text-success-ink">
          <CheckCircle2 className="h-4 w-4" />
          Pengaturan disimpan sebagai draft lokal.
        </div>
      )}
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Bell className="h-4 w-4 text-brand" />
              Notifikasi
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Toggle
              checked={notifications}
              onChange={setNotifications}
              label="Notifikasi penting"
              description="Terima pemberitahuan approval, stok kritis, dan gangguan sistem."
            />
            <Toggle
              checked={digest}
              onChange={setDigest}
              label="Ringkasan harian"
              description="Tampilkan ringkasan performa di awal hari kerja."
            />
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <MonitorCog className="h-4 w-4 text-brand" />
              Tampilan
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Toggle
              checked={compact}
              onChange={setCompact}
              label="Mode tabel ringkas"
              description="Gunakan jarak baris yang lebih padat untuk pekerjaan operasional."
            />
            <div className="rounded-control bg-surface-2 p-3 text-sm">
              <p className="font-semibold text-ink">Tema</p>
              <p className="mt-1 text-xs text-muted">
                Tema terang mengikuti design system Geprek Juara.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-brand" />
            Keamanan
          </CardTitle>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-sm font-semibold text-ink">Password dan akses akun</p>
            <p className="mt-1 text-xs text-muted">
              Perbarui password secara berkala untuk menjaga keamanan akun.
            </p>
          </div>
          <Link to="/ganti-password">
            <Button variant="secondary">Ganti password</Button>
          </Link>
        </CardContent>
      </Card>
      <div className="flex justify-end">
        <Button onClick={() => setNotice(true)}>Simpan pengaturan</Button>
      </div>
    </div>
  );
}
