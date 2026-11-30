import { Bell, CheckCheck, ClipboardCheck, Megaphone, Package } from "lucide-react";
import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { NOTIFICATION_COUNT_EVENT, NOTIFICATION_UNREAD_KEY } from "@/lib/notification-contract";
import { cn } from "@/lib/utils";

type Notification = { id: number; title: string; description: string; time: string; kind: "approval" | "announcement" | "stock"; unread: boolean };
const INITIAL_NOTIFICATIONS: Notification[] = [
  { id: 1, title: "Approval membutuhkan keputusan", description: "Void transaksi KMG-1004 menunggu review Anda.", time: "12 menit lalu", kind: "approval", unread: true },
  { id: 2, title: "Pengumuman baru untuk Jakarta", description: "Perubahan jadwal penerimaan bahan mulai 1 Desember.", time: "1 jam lalu", kind: "announcement", unread: true },
  { id: 3, title: "Stok ayam fillet menipis", description: "Cabang Kemang berada di bawah batas minimum.", time: "3 jam lalu", kind: "stock", unread: true },
  { id: 4, title: "Approval selesai", description: "Permintaan stok REQ-0247 telah disetujui.", time: "Kemarin", kind: "approval", unread: false },
];

function Icon({ kind }: { kind: Notification["kind"] }) { const IconComponent = kind === "approval" ? ClipboardCheck : kind === "announcement" ? Megaphone : Package; return <IconComponent className="h-4 w-4" />; }

export function NotificationsPage() {
  const [items, setItems] = useState(INITIAL_NOTIFICATIONS);
  const unread = items.filter((item) => item.unread).length;
  useEffect(() => {
    localStorage.setItem(NOTIFICATION_UNREAD_KEY, String(unread));
    window.dispatchEvent(new CustomEvent(NOTIFICATION_COUNT_EVENT, { detail: unread }));
  }, [unread]);
  function markRead(id: number) { setItems((current) => current.map((item) => item.id === id ? { ...item, unread: false } : item)); }
  function markAllRead() { setItems((current) => current.map((item) => ({ ...item, unread: false }))); }
  return <div className="space-y-6"><header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">Inbox OAS</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Notifikasi</h1><p className="mt-2 text-sm text-muted">Perubahan penting dari approval, pengumuman, dan kondisi operasional.</p></div><Button variant="secondary" onClick={markAllRead} disabled={unread === 0}><CheckCheck className="h-4 w-4" /> Tandai semua dibaca</Button></header><Card><CardHeader className="flex-row items-center justify-between"><CardTitle className="flex items-center gap-2">Semua notifikasi <Badge variant={unread ? "brand" : "neutral"}>{unread} belum dibaca</Badge></CardTitle><Bell className="h-5 w-5 text-muted" /></CardHeader><CardContent className="p-0">{items.map((item) => <article key={item.id} className={cn("flex gap-4 border-b border-border px-5 py-4 last:border-0", item.unread && "bg-brand-soft/40")}><span className={cn("grid h-10 w-10 shrink-0 place-items-center rounded-full", item.kind === "approval" ? "bg-warning-soft text-warning-ink" : item.kind === "announcement" ? "bg-brand-soft text-brand" : "bg-danger-soft text-danger-ink")}><Icon kind={item.kind} /></span><div className="min-w-0 flex-1"><div className="flex flex-wrap items-start justify-between gap-2"><div><h2 className="text-sm font-semibold text-ink">{item.title}</h2><p className="mt-1 text-sm leading-6 text-muted">{item.description}</p></div>{item.unread && <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-brand" aria-label="Belum dibaca" />}</div><div className="mt-2 flex items-center gap-3"><span className="text-xs text-muted-2">{item.time}</span>{item.unread && <button type="button" onClick={() => markRead(item.id)} className="text-xs font-semibold text-brand hover:underline">Tandai dibaca</button>}</div></div></article>)}</CardContent></Card></div>;
}
