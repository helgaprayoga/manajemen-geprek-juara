import { Activity, Calculator, Check, Crown, KeyRound, MapPinned, Plus, Search, ShieldCheck, Store, Truck, UserCog, UserMinus, Warehouse, WalletCards, type LucideIcon } from "lucide-react";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

type Section = "users" | "scope" | "audit";
const USERS = [{ name: "Owner Demo", email: "owner@geprekjuara.test", role: "Owner", scope: "Semua cabang", status: "Aktif" }, { name: "Area Manager Demo", email: "area.manager@geprekjuara.test", role: "Area Manager", scope: "Jakarta", status: "Aktif" }, { name: "Kasir Demo", email: "kasir@geprekjuara.test", role: "Kasir", scope: "Cabang Kemang", status: "Aktif" }, { name: "Budi Santoso", email: "budi@geprekjuara.test", role: "Store Manager", scope: "Cabang Tebet", status: "Nonaktif" }];
const AUDIT = [{ action: "Mengubah role pengguna", actor: "Owner Demo", target: "Budi Santoso → Store Manager", time: "30 Nov 2026, 09.32 WIB", level: "Sensitif" }, { action: "Menyetujui permintaan stok", actor: "Area Manager Demo", target: "REQ-0247", time: "30 Nov 2026, 08.44 WIB", level: "Workflow" }, { action: "Membuat pengumuman", actor: "Owner Demo", target: "ANN-028 · Semua area", time: "30 Nov 2026, 09.10 WIB", level: "Administrasi" }];
const ROLE_META: Record<string, { icon: LucideIcon; className: string }> = {
  Owner: { icon: Crown, className: "bg-warning-soft text-warning-ink" },
  "Area Manager": { icon: MapPinned, className: "bg-brand-soft text-brand" },
  "Store Manager": { icon: Store, className: "bg-success-soft text-success-ink" },
  Kasir: { icon: Calculator, className: "bg-surface-2 text-ink-2" },
  "Staf Gudang": { icon: Warehouse, className: "bg-surface-2 text-muted" },
  Procurement: { icon: Truck, className: "bg-warning-soft text-warning-ink" },
  Finance: { icon: WalletCards, className: "bg-success-soft text-success-ink" },
  "Admin Pusat": { icon: ShieldCheck, className: "bg-danger-soft text-danger-ink" },
};

function RoleBadge({ role }: { role: string }) {
  const meta = ROLE_META[role] ?? { icon: ShieldCheck, className: "bg-surface-2 text-ink-2" };
  const Icon = meta.icon;
  return <Badge variant="neutral" className={meta.className}><Icon className="h-3 w-3" /> {role}</Badge>;
}

export function IdentityAdminPage({ section = "users" }: { section?: Section }) {
  const active = section;
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [disabled, setDisabled] = useState<string[]>(["budi@geprekjuara.test"]);
  const filteredUsers = USERS.filter((user) => `${user.name} ${user.email} ${user.role}`.toLowerCase().includes(query.toLowerCase()));
  function toggleUser(email: string) { setDisabled((current) => current.includes(email) ? current.filter((item) => item !== email) : [...current, email]); }
  return <div className="space-y-6"><header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">Identity OAS</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">{active === "users" ? "Pengguna & hak akses" : active === "scope" ? "Penugasan cakupan" : "Audit log"}</h1><p className="mt-2 text-sm text-muted">Kelola identitas, role, cakupan data, dan jejak tindakan sensitif.</p></div>{active === "users" && <Button onClick={() => setOpen(true)}><Plus className="h-4 w-4" /> Tambah pengguna</Button>}</header>
    {active === "users" && <Card><CardHeader className="gap-4"><div className="flex flex-wrap items-center justify-between gap-3"><CardTitle>Daftar staf</CardTitle><div className="relative w-full sm:w-64"><Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" /><Input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Cari nama atau email..." className="pl-9" /></div></div></CardHeader><CardContent><div className="overflow-x-auto"><table className="w-full min-w-[760px] table-fixed text-left text-sm"><colgroup><col className="w-[27%]" /><col className="w-[19%]" /><col className="w-[22%]" /><col className="w-[14%]" /><col className="w-[18%]" /></colgroup><thead><tr className="border-b border-border text-[11px] uppercase tracking-[0.08em] text-muted-2"><th className="px-3 py-3">Pengguna</th><th className="px-3 py-3">Role</th><th className="px-3 py-3">Cakupan</th><th className="px-3 py-3">Status</th><th className="px-3 py-3 text-right">Aksi</th></tr></thead><tbody>{filteredUsers.map((user) => { const isDisabled = disabled.includes(user.email); return <tr key={user.email} className="border-b border-border last:border-0 hover:bg-surface-2"><td className="px-3 py-4"><p className="truncate font-semibold text-ink">{user.name}</p><p className="truncate text-xs text-muted">{user.email}</p></td><td className="px-3 py-4"><RoleBadge role={user.role} /></td><td className="truncate px-3 py-4 text-ink-2">{user.scope}</td><td className="px-3 py-4"><Badge variant={isDisabled ? "danger" : "success"}>{isDisabled ? "Nonaktif" : "Aktif"}</Badge></td><td className="px-3 py-4 text-right"><Button className="min-w-[112px] justify-center" size="sm" variant="secondary" onClick={() => toggleUser(user.email)}>{isDisabled ? <><Check className="h-3.5 w-3.5" /> Aktifkan</> : <><UserMinus className="h-3.5 w-3.5" /> Nonaktifkan</>}</Button></td></tr>; })}</tbody></table></div></CardContent></Card>}
    {active === "scope" && <Card><CardHeader><CardTitle>Scope per pengguna</CardTitle><p className="mt-1 text-sm text-muted">Scope membatasi data yang terlihat saat login, bukan sekadar menyembunyikan menu.</p></CardHeader><CardContent className="space-y-3">{USERS.map((user) => <div key={user.email} className="flex flex-wrap items-center gap-4 rounded-card border border-border p-4"><span className="grid h-10 w-10 place-items-center rounded-full bg-brand-soft text-brand"><KeyRound className="h-4 w-4" /></span><div className="min-w-0 flex-1"><p className="font-semibold text-ink">{user.name}</p><p className="text-xs text-muted">{user.email}</p></div><select defaultValue={user.scope} className="h-9 min-w-44 rounded-control border border-border-strong bg-surface px-3 text-sm text-ink"><option>Semua cabang</option><option>Jakarta</option><option>Cabang Kemang</option><option>Cabang Tebet</option><option>Gudang Pusat</option></select><Badge variant="success">Tersimpan</Badge></div>)}</CardContent></Card>}
    {active === "audit" && <Card><CardHeader><CardTitle>Aktivitas sensitif</CardTitle><p className="mt-1 text-sm text-muted">Log append-only untuk perubahan akses dan keputusan penting.</p></CardHeader><CardContent className="space-y-1">{AUDIT.map((item) => <div key={`${item.action}-${item.time}`} className="flex flex-wrap items-start gap-4 border-b border-border py-4 last:border-0"><span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-surface-2 text-muted"><Activity className="h-4 w-4" /></span><div className="min-w-0 flex-1"><div className="flex flex-wrap gap-2"><p className="font-semibold text-ink">{item.action}</p><Badge variant={item.level === "Sensitif" ? "danger" : "neutral"}>{item.level}</Badge></div><p className="mt-1 text-sm text-muted">{item.actor} · {item.target}</p><p className="mt-1 text-xs text-muted-2">{item.time}</p></div></div>)}</CardContent></Card>}
    <Dialog open={open} onOpenChange={setOpen} title="Tambah pengguna"><p className="text-sm leading-6 text-muted">Buat akun staf baru, lalu tetapkan role dan scope sebelum akun digunakan.</p><div className="mt-4 space-y-3"><label className="block text-sm font-semibold text-ink">Nama lengkap<Input placeholder="Nama staf" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Email kerja<Input type="email" placeholder="nama@geprekjuara.test" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Role<select className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal"><option>Store Manager</option><option>Area Manager</option><option>Kasir</option><option>Staf Gudang</option></select></label></div><div className="mt-5 flex justify-end gap-2"><Button variant="secondary" onClick={() => setOpen(false)}>Batal</Button><Button onClick={() => setOpen(false)}><UserCog className="h-4 w-4" /> Buat pengguna</Button></div></Dialog>
  </div>;
}
