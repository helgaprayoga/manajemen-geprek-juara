import {
  Check,
  ChevronRight,
  ClipboardCheck,
  Clock3,
  FileText,
  MessageSquare,
  Search,
  X,
} from "lucide-react";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

type Approval = {
  id: string;
  title: string;
  type: "Permintaan stok" | "Purchase order" | "Void transaksi";
  requester: string;
  scope: string;
  amount: string;
  submitted: string;
  note: string;
  history: { level: string; approver: string; status: string; date: string }[];
};

const INITIAL_APPROVALS: Approval[] = [
  {
    id: "APR-081",
    title: "Void transaksi KMG-1004",
    type: "Void transaksi",
    requester: "Dina Putri · Kasir",
    scope: "Cabang Kemang",
    amount: "Rp 42.000",
    submitted: "12 menit lalu",
    note: "Salah input nominal saat pembayaran tunai. Transaksi belum direkonsiliasi.",
    history: [
      {
        level: "Store Manager",
        approver: "Menunggu keputusan Anda",
        status: "Menunggu",
        date: "Sekarang",
      },
    ],
  },
  {
    id: "APR-080",
    title: "Permintaan bahan kering REQ-0248",
    type: "Permintaan stok",
    requester: "Raka Wijaya · Store Manager",
    scope: "Cabang Kemang",
    amount: "Rp 4.280.000",
    submitted: "1 jam lalu",
    note: "Replenishment mingguan: ayam fillet, beras premium, minyak goreng, dan tepung.",
    history: [
      {
        level: "Store Manager",
        approver: "Raka Wijaya",
        status: "Disetujui",
        date: "30 Nov, 07.50 WIB",
      },
      {
        level: "Area Manager",
        approver: "Menunggu keputusan Anda",
        status: "Menunggu",
        date: "Sekarang",
      },
    ],
  },
  {
    id: "APR-079",
    title: "Usulan Supplier Nusantara Fresh",
    type: "Purchase order",
    requester: "Raka Wijaya · Store Manager",
    scope: "Jakarta · 2 cabang",
    amount: "Supplier",
    submitted: "Kemarin, 16.20 WIB",
    note: "Supplier bahan segar dengan lead time 1 hari dan dokumen legal lengkap.",
    history: [
      {
        level: "Store Manager",
        approver: "Raka Wijaya",
        status: "Disetujui",
        date: "29 Nov, 15.55 WIB",
      },
      {
        level: "Area Manager",
        approver: "Menunggu keputusan Anda",
        status: "Menunggu",
        date: "Sekarang",
      },
    ],
  },
];

function typeVariant(type: Approval["type"]) {
  return type === "Void transaksi" ? "danger" : type === "Purchase order" ? "brand" : "warning";
}

export function ApprovalPage() {
  const [approvals, setApprovals] = useState(INITIAL_APPROVALS);
  const [selectedId, setSelectedId] = useState(INITIAL_APPROVALS[0].id);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [decision, setDecision] = useState<"approve" | "reject" | null>(null);
  const [comment, setComment] = useState("");
  const selected = approvals.find((approval) => approval.id === selectedId) ?? approvals[0];
  const visible = approvals.filter((approval) => {
    const matchesType = filter === "all" || approval.type === filter;
    const matchesSearch = `${approval.id} ${approval.title} ${approval.requester}`
      .toLowerCase()
      .includes(search.toLowerCase());
    return matchesType && matchesSearch;
  });

  function submitDecision() {
    if (!selected || !decision) return;
    setApprovals((current) => current.filter((approval) => approval.id !== selected.id));
    setDecision(null);
    setComment("");
  }

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">
            Workflow OAS
          </p>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">
            Inbox persetujuan
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-muted">
            Semua keputusan yang menunggu Anda, lengkap dengan jejak Store Manager hingga Area
            Manager.
          </p>
        </div>
        <Badge variant="warning">
          <Clock3 className="h-3.5 w-3.5" /> {approvals.length} menunggu
        </Badge>
      </header>

      <div className="grid gap-5 xl:grid-cols-[minmax(0,1.05fr)_minmax(380px,.95fr)]">
        <Card className="min-w-0">
          <CardHeader className="border-b border-border">
            <div className="flex w-full flex-wrap items-end justify-start gap-3">
              <div className="w-full sm:w-56">
                <p className="mb-1.5 font-display text-base font-semibold text-ink">Permintaan masuk</p>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" />
                  <Input
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                    placeholder="Cari permintaan..."
                    className="pl-9"
                  />
                </div>
              </div>
              <label className="block w-full space-y-1.5 text-xs font-semibold text-muted sm:w-44">
                <span>Jenis approval</span>
                <select
                  value={filter}
                  onChange={(event) => setFilter(event.target.value)}
                  aria-label="Filter jenis approval"
                  className="block h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-medium text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/20"
                >
                  <option value="all">Semua jenis</option>
                  <option value="Permintaan stok">Permintaan stok</option>
                  <option value="Purchase order">Purchase order</option>
                  <option value="Void transaksi">Void transaksi</option>
                </select>
              </label>
            </div>
          </CardHeader>
          <CardContent className="p-0">
            {visible.length === 0 ? (
              <div className="flex min-h-60 flex-col items-center justify-center gap-2 p-6 text-center">
                <ClipboardCheck className="h-8 w-8 text-muted-2" />
                <p className="font-semibold text-ink">Inbox sudah bersih</p>
                <p className="text-sm text-muted">
                  Tidak ada permintaan yang cocok dengan filter saat ini.
                </p>
              </div>
            ) : (
              visible.map((approval) => (
                <button
                  key={approval.id}
                  type="button"
                  onClick={() => setSelectedId(approval.id)}
                  className={cn(
                    "flex w-full items-start gap-3 border-b border-border px-5 py-4 text-left transition-colors hover:bg-surface-2",
                    selected?.id === approval.id && "bg-brand-soft/60",
                  )}
                >
                  <span className="mt-1 h-2.5 w-2.5 shrink-0 rounded-full bg-chart-amber" />
                  <span className="min-w-0 flex-1">
                    <span className="flex flex-wrap items-center gap-2">
                      <span className="font-semibold text-ink">{approval.title}</span>
                      <Badge variant={typeVariant(approval.type)}>{approval.type}</Badge>
                    </span>
                    <span className="mt-1 block text-xs text-muted">
                      {approval.id} · {approval.requester} · {approval.submitted}
                    </span>
                    <span className="mt-2 block text-sm font-semibold tabular-nums text-ink-2">
                      {approval.amount}
                    </span>
                  </span>
                  <ChevronRight className="mt-1 h-4 w-4 shrink-0 text-muted-2" />
                </button>
              ))
            )}
          </CardContent>
        </Card>

        {selected && (
          <Card className="min-w-0">
            <CardHeader className="border-b border-border pb-4">
              <div className="flex w-full items-start gap-3">
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-2">
                    {selected.id}
                  </p>
                  <CardTitle className="mt-1">{selected.title}</CardTitle>
                </div>
                <Badge variant="warning" className="ml-auto shrink-0">
                  Menunggu
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-5 pt-5">
              <div className="grid grid-cols-2 gap-3">
                <div className="rounded-control bg-surface-2 p-3">
                  <p className="text-xs text-muted">Pemohon</p>
                  <p className="mt-1 text-sm font-semibold text-ink">{selected.requester}</p>
                </div>
                <div className="rounded-control bg-surface-2 p-3">
                  <p className="text-xs text-muted">Cakupan</p>
                  <p className="mt-1 text-sm font-semibold text-ink">{selected.scope}</p>
                </div>
                <div className="rounded-control bg-surface-2 p-3">
                  <p className="text-xs text-muted">Nilai objek</p>
                  <p className="mt-1 text-sm font-semibold tabular-nums text-ink">
                    {selected.amount}
                  </p>
                </div>
                <div className="rounded-control bg-surface-2 p-3">
                  <p className="text-xs text-muted">Diajukan</p>
                  <p className="mt-1 text-sm font-semibold text-ink">{selected.submitted}</p>
                </div>
              </div>
              <div className="rounded-card border border-border p-4">
                <div className="flex items-center gap-2">
                  <FileText className="h-4 w-4 text-brand" />
                  <p className="text-sm font-semibold text-ink">Catatan permintaan</p>
                </div>
                <p className="mt-2 text-sm leading-6 text-muted">{selected.note}</p>
              </div>
              <div>
                <div className="mb-3 flex items-center gap-2">
                  <MessageSquare className="h-4 w-4 text-muted" />
                  <p className="text-sm font-semibold text-ink">Jejak persetujuan</p>
                </div>
                <div className="space-y-3">
                  {selected.history.map((item) => (
                    <div key={`${item.level}-${item.date}`} className="flex gap-3">
                      <span
                        className={cn(
                          "mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full",
                          item.status === "Menunggu" ? "bg-chart-amber" : "bg-chart-green",
                        )}
                      />
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap justify-between gap-2">
                          <p className="text-sm font-semibold text-ink">{item.level}</p>
                          <Badge
                            variant={item.status === "Menunggu" ? "warning" : "success"}
                            className="ml-auto shrink-0"
                          >
                            {item.status}
                          </Badge>
                        </div>
                        <p className="text-xs text-muted">
                          {item.approver} · {item.date}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              <div className="flex flex-wrap gap-2 border-t border-border pt-4">
                <Button variant="danger" onClick={() => setDecision("reject")}>
                  <X className="h-4 w-4" /> Tolak
                </Button>
                <Button onClick={() => setDecision("approve")}>
                  <Check className="h-4 w-4" /> Setujui
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      <Dialog
        open={decision !== null}
        onOpenChange={(open) => !open && setDecision(null)}
        title={decision === "approve" ? "Setujui permintaan" : "Tolak permintaan"}
      >
        <p className="text-sm leading-6 text-muted">
          Keputusan akan dicatat di audit log dan diteruskan ke pemohon. Catatan membantu tim
          memahami alasan keputusan.
        </p>
        <textarea
          value={comment}
          onChange={(event) => setComment(event.target.value)}
          placeholder="Catatan keputusan (opsional)"
          className="mt-4 min-h-24 w-full resize-y rounded-control border border-border-strong bg-surface px-3 py-2 text-sm text-ink outline-none placeholder:text-muted-2 focus:border-brand focus:ring-2 focus:ring-brand/20"
        />
        <div className="mt-5 flex justify-end gap-2">
          <Button variant="secondary" onClick={() => setDecision(null)}>
            Batal
          </Button>
          <Button variant={decision === "approve" ? "primary" : "danger"} onClick={submitDecision}>
            {decision === "approve" ? "Konfirmasi persetujuan" : "Konfirmasi penolakan"}
          </Button>
        </div>
      </Dialog>
    </div>
  );
}
