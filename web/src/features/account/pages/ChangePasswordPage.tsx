import { CheckCircle2, KeyRound } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function ChangePasswordPage() {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [notice, setNotice] = useState<string | null>(null);
  const mismatch = confirmation.length > 0 && next !== confirmation;

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (next.length < 8 || mismatch || !current) return;
    setNotice("Password baru tersimpan sebagai perubahan lokal.");
    setCurrent("");
    setNext("");
    setConfirmation("");
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <header>
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">
          Keamanan akun
        </p>
        <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">
          Ganti password
        </h1>
        <p className="mt-2 text-sm text-muted">
          Gunakan password yang panjang dan tidak digunakan di layanan lain.
        </p>
      </header>
      {notice && (
        <div className="flex items-center gap-2 rounded-control border border-success-ink/20 bg-success-soft px-4 py-3 text-sm text-success-ink">
          <CheckCircle2 className="h-4 w-4" />
          {notice}
        </div>
      )}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <span className="grid h-9 w-9 place-items-center rounded-control bg-brand-soft text-brand">
              <KeyRound className="h-4 w-4" />
            </span>
            <CardTitle>Password akun</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <form className="space-y-4" onSubmit={submit}>
            <label className="block text-sm font-semibold text-ink">
              Password saat ini
              <Input
                type="password"
                value={current}
                onChange={(event) => setCurrent(event.target.value)}
                className="mt-2"
                required
              />
            </label>
            <label className="block text-sm font-semibold text-ink">
              Password baru
              <Input
                type="password"
                value={next}
                onChange={(event) => setNext(event.target.value)}
                className="mt-2"
                minLength={8}
                required
              />
            </label>
            <p className="-mt-2 text-xs text-muted">Minimal 8 karakter.</p>
            <label className="block text-sm font-semibold text-ink">
              Konfirmasi password baru
              <Input
                type="password"
                value={confirmation}
                onChange={(event) => setConfirmation(event.target.value)}
                className="mt-2"
                required
              />
              {mismatch && (
                <span className="mt-1 block text-xs text-danger-ink">Password belum sama.</span>
              )}
            </label>
            <div className="flex flex-wrap justify-end gap-2 border-t border-border pt-4">
              <Link
                to="/profil"
                className="inline-flex h-10 items-center rounded-control border border-border-strong px-4 text-sm font-semibold text-ink hover:bg-surface-2"
              >
                Batal
              </Link>
              <Button type="submit" disabled={!current || next.length < 8 || mismatch}>
                Simpan password
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
