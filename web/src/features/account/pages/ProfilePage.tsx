import { Camera, KeyRound, Save, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/lib/auth";
import { initials } from "@/lib/utils";

export function ProfilePage() {
  const { user, me } = useAuth();
  const [name, setName] = useState(user?.full_name ?? "");
  const [email, setEmail] = useState(user?.email ?? "");
  const [notice, setNotice] = useState<string | null>(null);

  if (!user) return null;

  return (
    <div className="space-y-6">
      <header>
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">Akun saya</p>
        <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Profil</h1>
        <p className="mt-2 max-w-2xl text-sm text-muted">
          Kelola informasi dasar dan akses akun Anda.
        </p>
      </header>

      {notice && (
        <div className="rounded-control border border-success-ink/20 bg-success-soft px-4 py-3 text-sm text-success-ink">
          {notice}
        </div>
      )}

      <div className="grid gap-5 xl:grid-cols-[minmax(0,.8fr)_minmax(0,1.2fr)]">
        <Card>
          <CardContent className="flex flex-col items-center p-6 text-center">
            <div className="relative">
              <span className="grid h-24 w-24 place-items-center rounded-full bg-brand text-2xl font-bold text-white">
                {initials(user.full_name)}
              </span>
              <button
                type="button"
                aria-label="Ubah foto profil"
                className="absolute bottom-0 right-0 grid h-8 w-8 place-items-center rounded-full border-2 border-surface bg-surface-2 text-muted shadow-card hover:text-brand"
              >
                <Camera className="h-4 w-4" />
              </button>
            </div>
            <h2 className="mt-4 font-display text-lg font-bold text-ink">{user.full_name}</h2>
            <p className="mt-1 text-sm text-muted">{user.email}</p>
            <Badge variant="brand" className="mt-4">
              {user.roles[0]?.replaceAll("_", " ") ?? "Pengguna"}
            </Badge>
            <div className="mt-6 w-full border-t border-border pt-5 text-left">
              <p className="text-xs font-semibold uppercase tracking-wide text-muted-2">
                Scope akses
              </p>
              <p className="mt-2 text-sm font-semibold text-ink">
                {me?.scope_all ? "Semua cabang" : "Scope terbatas"}
              </p>
              <p className="mt-1 text-xs leading-5 text-muted">
                Scope ditentukan oleh administrator pusat dan digunakan untuk membatasi data yang
                Anda lihat.
              </p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Informasi dasar</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <label className="block text-sm font-semibold text-ink">
              Nama lengkap
              <Input
                value={name}
                onChange={(event) => setName(event.target.value)}
                className="mt-2"
              />
            </label>
            <label className="block text-sm font-semibold text-ink">
              Email kerja
              <Input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="mt-2"
              />
            </label>
            <label className="block text-sm font-semibold text-ink">
              Role
              <Input value={user.roles.join(", ")} readOnly className="mt-2 bg-surface-2" />
            </label>
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
              <Link
                to="/ganti-password"
                className="inline-flex items-center gap-2 text-sm font-semibold text-brand hover:underline"
              >
                <KeyRound className="h-4 w-4" /> Ganti password
              </Link>
              <Button onClick={() => setNotice("Perubahan profil disimpan sebagai draft lokal.")}>
                <Save className="h-4 w-4" /> Simpan perubahan
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardContent className="flex gap-3 p-4 text-sm text-muted">
          <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-success-ink" />
          <p>
            Akses menu dan data tetap mengikuti role serta scope yang ditetapkan untuk akun ini.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
