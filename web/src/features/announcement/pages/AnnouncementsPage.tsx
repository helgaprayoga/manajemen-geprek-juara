import { Megaphone, Plus, Send, Users } from "lucide-react";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

type Announcement = { id: string; title: string; body: string; audience: string; date: string; status: "Terkirim" | "Terjadwal" };

const INITIAL_ANNOUNCEMENTS: Announcement[] = [
  { id: "ANN-028", title: "Briefing operasional akhir tahun", body: "Briefing seluruh Store Manager dilaksanakan Senin pukul 08.00 WIB.", audience: "Semua area · Store Manager", date: "30 Nov 2026, 09.10 WIB", status: "Terkirim" },
  { id: "ANN-027", title: "Perubahan jadwal penerimaan bahan", body: "Penerimaan supplier segar dipindahkan ke pukul 06.30 WIB mulai 1 Desember.", audience: "Jakarta · Semua cabang", date: "29 Nov 2026, 14.20 WIB", status: "Terkirim" },
  { id: "ANN-026", title: "Pemeliharaan sistem", body: "Sistem akan masuk maintenance singkat malam ini.", audience: "Semua staf", date: "30 Nov 2026, 22.00 WIB", status: "Terjadwal" },
];

export function AnnouncementsPage() {
  const [items, setItems] = useState(INITIAL_ANNOUNCEMENTS);
  const [open, setOpen] = useState(false);
  const [selected, setSelected] = useState<Announcement | null>(null);
  const [title, setTitle] = useState("");
  const [body, setBody] = useState("");
  const [audience, setAudience] = useState("Semua staf");

  function publish() {
    if (!title.trim() || !body.trim()) return;
    setItems((current) => [{ id: `ANN-${String(current.length + 29).padStart(3, "0")}`, title, body, audience, date: "Baru saja", status: "Terkirim" }, ...current]);
    setTitle(""); setBody(""); setOpen(false);
  }

  return <div className="space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">Communication OAS</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Pengumuman</h1><p className="mt-2 text-sm text-muted">Satu kanal informasi untuk area, cabang, dan staf yang perlu tahu.</p></div><Button onClick={() => setOpen(true)}><Plus className="h-4 w-4" /> Buat pengumuman</Button></header>
    <div className="grid gap-4 sm:grid-cols-3"><Card><CardContent className="flex items-center gap-3 p-5"><span className="grid h-10 w-10 place-items-center rounded-control bg-brand-soft text-brand"><Megaphone className="h-5 w-5" /></span><div><p className="text-xs text-muted">Total terkirim</p><p className="font-display text-xl font-bold tabular-nums text-ink">24</p></div></CardContent></Card><Card><CardContent className="flex items-center gap-3 p-5"><span className="grid h-10 w-10 place-items-center rounded-control bg-success-soft text-success-ink"><Users className="h-5 w-5" /></span><div><p className="text-xs text-muted">Penerima aktif</p><p className="font-display text-xl font-bold tabular-nums text-ink">86</p></div></CardContent></Card><Card><CardContent className="flex items-center gap-3 p-5"><span className="grid h-10 w-10 place-items-center rounded-control bg-warning-soft text-warning-ink"><Send className="h-5 w-5" /></span><div><p className="text-xs text-muted">Terjadwal</p><p className="font-display text-xl font-bold tabular-nums text-ink">1</p></div></CardContent></Card></div>
     <Card><CardHeader><CardTitle>Riwayat pengumuman</CardTitle></CardHeader><CardContent className="space-y-1">{items.map((item) => <button key={item.id} type="button" onClick={() => setSelected(item)} className="flex w-full flex-wrap gap-4 border-b border-border py-4 text-left transition-colors last:border-0 hover:bg-surface-2"><span className="grid h-10 w-10 shrink-0 place-items-center rounded-control bg-surface-2 text-muted"><Megaphone className="h-4 w-4" /></span><span className="min-w-0 flex-1"><span className="flex flex-wrap items-center gap-2"><span className="font-semibold text-ink">{item.title}</span><Badge variant={item.status === "Terkirim" ? "success" : "warning"}>{item.status}</Badge></span><span className="mt-1 block text-sm leading-6 text-muted">{item.body}</span><span className="mt-2 block text-xs text-muted-2">{item.audience} · {item.date} · {item.id}</span></span></button>)}</CardContent></Card>
     <Dialog open={open} onOpenChange={setOpen} title="Buat pengumuman"><div className="space-y-4"><label className="block text-sm font-semibold text-ink">Judul<Input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Contoh: Briefing operasional" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Pesan<textarea value={body} onChange={(event) => setBody(event.target.value)} placeholder="Tulis informasi yang perlu diketahui staf..." className="mt-2 min-h-28 w-full rounded-control border border-border-strong bg-surface px-3 py-2 text-sm font-normal text-ink outline-none placeholder:text-muted-2 focus:border-brand focus:ring-2 focus:ring-brand/20" /></label><label className="block text-sm font-semibold text-ink">Kirim ke<select value={audience} onChange={(event) => setAudience(event.target.value)} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/20"><option>Semua staf</option><option>Semua area · Store Manager</option><option>Jakarta · Semua cabang</option><option>Cabang Kemang</option></select></label></div><div className="mt-5 flex justify-end gap-2"><Button variant="secondary" onClick={() => setOpen(false)}>Batal</Button><Button onClick={publish} disabled={!title.trim() || !body.trim()}><Send className="h-4 w-4" /> Kirim pengumuman</Button></div></Dialog>
     <Dialog open={Boolean(selected)} onOpenChange={(nextOpen) => !nextOpen && setSelected(null)} title={selected?.title ?? "Detail pengumuman"}>{selected && <div className="space-y-5"><div className="flex flex-wrap items-center gap-2"><Badge variant={selected.status === "Terkirim" ? "success" : "warning"}>{selected.status}</Badge><span className="text-xs text-muted-2">{selected.id} · {selected.date}</span></div><p className="whitespace-pre-wrap text-sm leading-7 text-ink-2">{selected.body}</p><div className="rounded-control bg-surface-2 p-4"><p className="text-xs font-semibold uppercase tracking-[0.12em] text-muted-2">Penerima</p><p className="mt-1 text-sm font-semibold text-ink">{selected.audience}</p></div></div>}</Dialog>
  </div>;
}
