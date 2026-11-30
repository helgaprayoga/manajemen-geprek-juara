import { zodResolver } from "@hookform/resolvers/zod";
import {
  AlertTriangle,
  ArrowDownToLine,
  ArrowUpRight,
  BookOpen,
  Check,
  ClipboardCheck,
  ClipboardList,
  Clock3,
  FileText,
  Package,
  Plus,
  RefreshCw,
  Search,
  Send,
  ShieldCheck,
  Sparkles,
  Truck,
  Users,
  Wallet,
  X,
} from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useSearchParams } from "react-router-dom";
import { z } from "zod";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { cn } from "@/lib/utils";

export type OperationsSection =
  | "inventory"
  | "requests"
  | "receiving"
  | "supplier-orders"
  | "opname"
  | "shipments"
  | "purchase-orders"
  | "expenses"
  | "master-menu"
  | "master-items"
  | "master-org"
  | "suppliers"
  | "approvals"
  | "orders"
  | "reports"
  | "knowledge"
  | "dss"
  | "expert";

type Row = {
  id: string;
  name: string;
  detail: string;
  value: string;
  status: "Aman" | "Perlu perhatian" | "Menunggu" | "Disetujui" | "Ditolak" | "Selesai";
};

const CONFIG: Record<OperationsSection, { title: string; eyebrow: string; description: string; icon: typeof Package }> = {
  inventory: { title: "Stok & Bahan", eyebrow: "Gudang cabang", description: "Pantau saldo, batas minimum, dan item yang mendekati kedaluwarsa.", icon: Package },
  requests: { title: "Permintaan Stok", eyebrow: "Replenishment", description: "Buat dan pantau permintaan bahan kering dengan saran kebutuhan D1.", icon: ClipboardList },
  receiving: { title: "Goods Receipt", eyebrow: "Penerimaan", description: "Catat jumlah diterima, kondisi barang, dan selisih pengiriman.", icon: ArrowDownToLine },
  "supplier-orders": { title: "Pesanan Bahan Segar", eyebrow: "Supplier resmi", description: "Pesan bahan segar dengan harga kontrak supplier yang disetujui.", icon: Truck },
  opname: { title: "Stok Opname", eyebrow: "Kontrol stok", description: "Bandingkan stok sistem dengan hitung fisik dan dokumentasikan selisih.", icon: ClipboardCheck },
  shipments: { title: "Delivery Order", eyebrow: "Gudang pusat", description: "Proses permintaan cabang yang disetujui menjadi pengiriman.", icon: Send },
  "purchase-orders": { title: "Purchase Order", eyebrow: "Procurement", description: "Buat PO supplier, simpan item, dan pantau status pemesanan.", icon: FileText },
  expenses: { title: "Biaya Operasional", eyebrow: "Store manager", description: "Catat pengeluaran harian cabang berdasarkan kategori dan tanggal.", icon: Wallet },
  "master-menu": { title: "Master Menu", eyebrow: "Admin pusat", description: "Kelola menu, kategori, harga, level pedas, dan ketersediaan cabang.", icon: Sparkles },
  "master-items": { title: "Master Bahan & Resep", eyebrow: "Master data", description: "Kelola item bahan, satuan, dan komposisi resep/BOM.", icon: Package },
  "master-org": { title: "Master Organisasi", eyebrow: "Master data", description: "Kelola area, cabang, gudang, dan struktur operasional.", icon: Users },
  suppliers: { title: "Usulan Supplier", eyebrow: "Review berjenjang", description: "Tinjau usulan supplier dari Store Manager hingga keputusan Procurement.", icon: ShieldCheck },
  approvals: { title: "Approval Center", eyebrow: "Workflow", description: "Selesaikan permintaan stok, PO, dan void yang membutuhkan keputusan.", icon: ClipboardCheck },
  orders: { title: "Pesanan", eyebrow: "TPS", description: "Pantau pesanan pelanggan dan transaksi yang masuk dari cabang.", icon: ClipboardList },
  reports: { title: "Laporan Operasional", eyebrow: "MIS", description: "Baca ringkasan stok, penjualan, biaya, dan rekonsiliasi cabang.", icon: FileText },
  knowledge: { title: "Knowledge Base", eyebrow: "KMS", description: "Baca SOP dan FAQ operasional yang berlaku di cabang.", icon: BookOpen },
  dss: { title: "Rekomendasi DSS", eyebrow: "Decision support", description: "Gunakan sinyal data untuk memprioritaskan replenishment dan menu.", icon: Sparkles },
  expert: { title: "Expert System", eyebrow: "Diagnosis", description: "Telusuri diagnosis operasional berbasis gejala dan aturan bisnis.", icon: AlertTriangle },
};

const STOCK_ROWS: Row[] = [
  { id: "STK-001", name: "Ayam fillet", detail: "kg · diperbarui 4 menit lalu", value: "42 / 80 kg", status: "Perlu perhatian" },
  { id: "STK-002", name: "Cabai rawit", detail: "kg · kedaluwarsa 3 hari", value: "18 / 12 kg", status: "Perlu perhatian" },
  { id: "STK-003", name: "Beras premium", detail: "kg · aman", value: "146 / 100 kg", status: "Aman" },
  { id: "STK-004", name: "Minyak goreng", detail: "liter · aman", value: "82 / 60 L", status: "Aman" },
  { id: "STK-005", name: "Keju cheddar", detail: "kg · kedaluwarsa 9 hari", value: "11 / 8 kg", status: "Aman" },
];

const REQUEST_ROWS: Row[] = [
  { id: "REQ-0248", name: "Permintaan bahan kering", detail: "Cabang Kemang · 30 Nov 2026", value: "Rp 4.280.000", status: "Menunggu" },
  { id: "REQ-0247", name: "Permintaan replenishment", detail: "Cabang Tebet · 29 Nov 2026", value: "Rp 2.850.000", status: "Disetujui" },
  { id: "REQ-0246", name: "Permintaan bahan kering", detail: "Cabang Kemang · 28 Nov 2026", value: "Rp 1.920.000", status: "Ditolak" },
];

const RECEIVING_ROWS: Row[] = [
  { id: "GR-0098", name: "Beras premium + minyak", detail: "PO-0182 · Supplier Makmur", value: "96% diterima", status: "Perlu perhatian" },
  { id: "GR-0097", name: "Ayam fillet", detail: "PO-0180 · Supplier Segar Jaya", value: "100% diterima", status: "Selesai" },
];

const APPROVAL_ROWS: Row[] = [
  { id: "APR-081", name: "Void KMG-1004", detail: "Kasir · salah input nominal", value: "Rp 42.000", status: "Menunggu" },
  { id: "APR-080", name: "REQ-0248", detail: "Permintaan stok cabang", value: "Rp 4.280.000", status: "Menunggu" },
  { id: "APR-079", name: "Usulan Supplier Nusantara", detail: "Rekomendasi Area Manager", value: "Supplier", status: "Menunggu" },
];

const ROWS_BY_SECTION: Partial<Record<OperationsSection, Row[]>> = {
  inventory: STOCK_ROWS,
  requests: REQUEST_ROWS,
  receiving: RECEIVING_ROWS,
  "supplier-orders": [
    { id: "FRESH-013", name: "Ayam fillet 80 kg", detail: "Segar Jaya · harga kontrak", value: "Rp 6.400.000", status: "Menunggu" },
    { id: "FRESH-012", name: "Cabai rawit 25 kg", detail: "Nusantara Fresh · harga kontrak", value: "Rp 1.875.000", status: "Disetujui" },
  ],
  opname: [
    { id: "OP-0032", name: "Opname mingguan KMG", detail: "30 Nov 2026 · Store Manager", value: "Selisih 2,4%", status: "Menunggu" },
    { id: "OP-0031", name: "Opname mingguan TBT", detail: "29 Nov 2026 · Store Manager", value: "Selisih 0,8%", status: "Selesai" },
  ],
  shipments: [
    { id: "DO-0042", name: "Pengiriman ke Cabang Tebet", detail: "REQ-0247 · Gudang Pusat", value: "12 item", status: "Menunggu" },
    { id: "DO-0041", name: "Pengiriman ke Cabang Kemang", detail: "REQ-0244 · Dalam perjalanan", value: "8 item", status: "Selesai" },
  ],
  "purchase-orders": [
    { id: "PO-0182", name: "Supplier Makmur", detail: "Beras, minyak, tepung · 30 Nov", value: "Rp 8.240.000", status: "Menunggu" },
    { id: "PO-0181", name: "Segar Jaya", detail: "Ayam fillet · 29 Nov", value: "Rp 6.400.000", status: "Disetujui" },
  ],
  expenses: [
    { id: "EXP-110", name: "Transport operasional", detail: "30 Nov 2026 · Cabang Kemang", value: "Rp 185.000", status: "Selesai" },
    { id: "EXP-109", name: "Perbaikan freezer", detail: "29 Nov 2026 · Cabang Kemang", value: "Rp 750.000", status: "Menunggu" },
  ],
  "master-menu": [
    { id: "MNU-001", name: "Ayam Geprek Original", detail: "Paket · tersedia di 3 cabang", value: "Rp 18.000", status: "Aman" },
    { id: "MNU-002", name: "Ayam Geprek Keju", detail: "Paket · tersedia di 2 cabang", value: "Rp 23.000", status: "Aman" },
    { id: "MNU-003", name: "Kulit Crispy", detail: "Lauk · tersedia di 3 cabang", value: "Rp 12.000", status: "Aman" },
  ],
  "master-items": [
    { id: "ITM-001", name: "Ayam fillet", detail: "kg · BOM 3 resep", value: "Rp 80.000/kg", status: "Aman" },
    { id: "ITM-002", name: "Beras premium", detail: "kg · BOM 8 resep", value: "Rp 15.000/kg", status: "Aman" },
  ],
  "master-org": [
    { id: "ORG-001", name: "Cabang Kemang", detail: "JKT · 1 gudang cabang", value: "Aktif", status: "Aman" },
    { id: "ORG-002", name: "Cabang Tebet", detail: "JKT · 1 gudang cabang", value: "Aktif", status: "Aman" },
    { id: "ORG-003", name: "Cabang Dago", detail: "BDG · 1 gudang cabang", value: "Aktif", status: "Aman" },
  ],
  suppliers: [
    { id: "SUP-021", name: "Nusantara Fresh", detail: "Diusulkan Store Manager · 28 Nov", value: "Review procurement", status: "Menunggu" },
    { id: "SUP-020", name: "Segar Jaya", detail: "Supplier resmi · 3 cabang", value: "Approved", status: "Disetujui" },
  ],
  approvals: APPROVAL_ROWS,
  orders: [
    { id: "PES-0104", name: "Pesanan pelanggan", detail: "Cabang Kemang · 4 menit lalu", value: "Rp 46.000", status: "Menunggu" },
    { id: "KMG-1004", name: "Transaksi kasir", detail: "Cabang Kemang · 12 menit lalu", value: "Rp 42.000", status: "Selesai" },
  ],
};

const requestSchema = z.object({
  item: z.string().min(2, "Pilih bahan"),
  quantity: z.coerce.number().positive("Jumlah harus lebih dari 0"),
  note: z.string().max(120).optional(),
});

type RequestForm = z.infer<typeof requestSchema>;

function statusVariant(status: Row["status"]) {
  if (status === "Aman" || status === "Selesai" || status === "Disetujui") return "success" as const;
  if (status === "Perlu perhatian" || status === "Menunggu") return "warning" as const;
  return "danger" as const;
}

function metricFor(section: OperationsSection) {
  if (section === "inventory") return [
    ["Saldo stok", "Rp 48,6 jt", "3,2% dari bulan lalu", Package],
    ["Di bawah minimum", "2 item", "Ayam fillet, cabai rawit", AlertTriangle],
    ["Kedaluwarsa < 7 hari", "1 item", "Cabai rawit · 3 hari", Clock3],
    ["Sinkronisasi terakhir", "4 mnt", "TPS cabang Kemang", RefreshCw],
  ] as const;
  if (section === "requests" || section === "approvals") return [
    ["Menunggu keputusan", "3", "2 stok · 1 void", ClipboardCheck],
    ["Disetujui bulan ini", "24", "+8,4% vs bulan lalu", Check],
    ["Nilai permintaan", "Rp 48,2 jt", "periode berjalan", Wallet],
    ["Rata-rata SLA", "3,4 jam", "target ≤ 4 jam", Clock3],
  ] as const;
  if (section === "expenses") return [
    ["Pengeluaran hari ini", "Rp 935 rb", "2 transaksi", Wallet],
    ["Bulan berjalan", "Rp 18,4 jt", "-4,2% vs target", ArrowUpRight],
    ["Menunggu review", "1", "Perbaikan freezer", Clock3],
    ["Kategori terbesar", "Operasional", "42% dari total", Package],
  ] as const;
  return [
    ["Item aktif", "126", "di seluruh katalog", Package],
    ["Menunggu tindakan", "4", "perlu diproses hari ini", ClipboardList],
    ["Nilai periode ini", "Rp 12,8 jt", "+6,1% vs periode lalu", Wallet],
    ["Data terakhir", "2 mnt", "sinkronisasi MIS", RefreshCw],
  ] as const;
}

export function OperationsPage({ section }: { section: OperationsSection }) {
  const config = CONFIG[section];
  const Icon = config.icon;
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.get("q") ?? "";
  const status = searchParams.get("status") ?? "all";
  const [showForm, setShowForm] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const [rows, setRows] = useState(ROWS_BY_SECTION[section] ?? []);
  const metrics = metricFor(section);
  const form = useForm<RequestForm>({
    resolver: zodResolver(requestSchema),
    defaultValues: { item: "Ayam fillet", quantity: 80, note: "" },
  });

  const filteredRows = rows.filter((row) => {
    const matchesQuery = `${row.id} ${row.name} ${row.detail}`.toLowerCase().includes(query.toLowerCase());
    return matchesQuery && (status === "all" || row.status === status);
  });

  function setFilter(key: "q" | "status", value: string) {
    const next = new URLSearchParams(searchParams);
    if (!value || (key === "status" && value === "all")) next.delete(key);
    else next.set(key, value);
    setSearchParams(next);
  }

  function submitRequest(values: RequestForm) {
    setShowForm(false);
    setNotice(`Permintaan ${values.item} sebanyak ${values.quantity} berhasil dikirim dan menunggu approval.`);
    form.reset();
  }

  function updateRow(id: string, next: Row["status"]) {
    setRows((current) => current.map((row) => (row.id === id ? { ...row, status: next } : row)));
    setNotice(`${id} diperbarui menjadi ${next.toLowerCase()}.`);
  }

  const stockRequestForm = section === "inventory" || section === "requests";
  const canCreate = !["orders", "reports", "knowledge", "dss", "expert", "approvals"].includes(section);
  const primaryLabel = section === "orders" ? "Refresh status" : section === "approvals" ? "Review queue" : section === "inventory" || section === "requests" ? "Buat permintaan stok" : section === "opname" ? "Mulai stok opname" : section === "expenses" ? "Catat pengeluaran" : section.startsWith("master") ? "Tambah data" : "Buat transaksi";

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.18em] text-muted">
            <Icon className="h-3.5 w-3.5" /> {config.eyebrow}
          </p>
          <h1 className="mt-1 font-display text-2xl font-bold text-ink sm:text-3xl">{config.title}</h1>
          <p className="mt-1 max-w-2xl text-sm text-muted">{config.description}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="secondary" size="sm" onClick={() => setNotice("Data berhasil disegarkan.")}>
            <RefreshCw className="h-4 w-4" /> Sinkronkan
          </Button>
          <Button size="sm" onClick={() => canCreate ? setShowForm(true) : setNotice(section === "orders" ? "Status pesanan diperbarui." : "Queue sudah diperbarui.")}>
            <Plus className="h-4 w-4" /> {primaryLabel}
          </Button>
        </div>
      </div>

      {notice && (
        <div className="flex items-center justify-between rounded-control border border-success-border bg-success-soft px-4 py-3 text-sm text-success-ink">
          <span>{notice}</span>
          <button type="button" aria-label="Tutup notifikasi" onClick={() => setNotice(null)}><X className="h-4 w-4" /></button>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map(([label, value, hint, MetricIcon]) => (
          <Card key={label} className="p-4 sm:p-5">
            <div className="flex items-start justify-between gap-3">
              <p className="text-sm font-medium text-muted">{label}</p>
              <span className="grid h-9 w-9 place-items-center rounded-control bg-surface-2 text-ink-2"><MetricIcon className="h-[18px] w-[18px]" /></span>
            </div>
            <p className="mt-3 whitespace-nowrap font-display text-xl font-bold tabular text-ink sm:text-2xl">{value}</p>
            <p className="mt-1 text-xs leading-5 text-muted">{hint}</p>
          </Card>
        ))}
      </div>

      {section === "inventory" && (
        <div className="grid gap-4 lg:grid-cols-[1.5fr_1fr]">
          <Card>
            <CardHeader><CardTitle>Perlu perhatian</CardTitle><Badge variant="warning">2 item</Badge></CardHeader>
            <CardContent className="space-y-3">
              <AlertRow title="Ayam fillet di bawah minimum" detail="42 kg tersisa · minimum 80 kg" tone="danger" />
              <AlertRow title="Cabai rawit mendekati kedaluwarsa" detail="Batch CR-112 · tersisa 3 hari" tone="warning" />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>Aksi cepat</CardTitle></CardHeader>
            <CardContent className="grid gap-2 sm:grid-cols-2 lg:grid-cols-1">
              <QuickLink to="/permintaan-stok" icon={ClipboardList} label="Ajukan replenishment" />
              <QuickLink to="/penerimaan" icon={ArrowDownToLine} label="Catat goods receipt" />
              <QuickLink to="/opname" icon={ClipboardCheck} label="Mulai stok opname" />
            </CardContent>
          </Card>
        </div>
      )}

      <Card>
        <CardHeader>
          <div><CardTitle>{section === "inventory" ? "Saldo stok cabang" : "Daftar transaksi"}</CardTitle><p className="mt-1 text-xs text-muted">Filter dan cari data dalam cakupan cabang aktif.</p></div>
          <div className="flex items-center gap-2">
            <div className="relative hidden sm:block"><Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" /><Input value={query} onChange={(event) => setFilter("q", event.target.value)} placeholder="Cari..." className="h-9 w-48 pl-9" /></div>
            <select value={status} onChange={(event) => setFilter("status", event.target.value)} className="h-9 rounded-control border border-border-strong bg-surface px-3 text-xs text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/20"><option value="all">Semua status</option><option value="Menunggu">Menunggu</option><option value="Perlu perhatian">Perlu perhatian</option><option value="Disetujui">Disetujui</option><option value="Selesai">Selesai</option><option value="Ditolak">Ditolak</option></select>
          </div>
        </CardHeader>
        <Table>
          <TableHeader><TableRow><TableHead className="w-[100px]">ID</TableHead><TableHead>Item / transaksi</TableHead><TableHead>Detail</TableHead><TableHead className="w-[140px]">Nilai</TableHead><TableHead className="w-[130px]">Status</TableHead><TableHead className="w-[180px] text-right">Aksi</TableHead></TableRow></TableHeader>
          <TableBody>
            {filteredRows.map((row) => (
              <TableRow key={row.id}>
                <TableCell className="w-[100px] font-mono text-xs text-muted">{row.id}</TableCell>
                <TableCell className="font-semibold text-ink">{row.name}</TableCell>
                <TableCell className="max-w-[260px] text-xs text-muted">{row.detail}</TableCell>
                <TableCell className="w-[140px] tabular text-ink">{row.value}</TableCell>
                <TableCell className="w-[130px]"><Badge variant={statusVariant(row.status)}>{row.status}</Badge></TableCell>
                <TableCell className="w-[180px] text-right">
                  {section === "approvals" && row.status === "Menunggu" ? <div className="flex justify-end gap-1"><Button className="min-w-[74px] justify-center" size="sm" variant="ghost" onClick={() => updateRow(row.id, "Disetujui")}><Check className="h-4 w-4" /> Setujui</Button><Button className="min-w-[64px] justify-center" size="sm" variant="ghost" onClick={() => updateRow(row.id, "Ditolak")}><X className="h-4 w-4" /> Tolak</Button></div> : <Button className="min-w-[64px] justify-center" size="sm" variant="ghost" onClick={() => setNotice(`Detail ${row.id} dibuka.`)}>Detail</Button>}
                </TableCell>
              </TableRow>
            ))}
            {filteredRows.length === 0 && <TableRow><TableCell colSpan={6} className="py-10 text-center text-sm text-muted">Tidak ada data yang cocok.</TableCell></TableRow>}
          </TableBody>
        </Table>
        <div className="flex items-center justify-between border-t border-border px-5 py-3 text-xs text-muted"><span>Menampilkan {filteredRows.length} dari {rows.length} data</span><span>Halaman 1 dari 1</span></div>
      </Card>

      <Dialog
        open={showForm}
        onOpenChange={setShowForm}
        title={stockRequestForm ? "Permintaan stok bahan kering" : `Input ${config.title}`}
      >
        {stockRequestForm ? (
          <RequestStockForm form={form} onSubmit={submitRequest} onClose={() => setShowForm(false)} />
        ) : (
          <OperationsActionForm
            section={section}
            onClose={() => setShowForm(false)}
            onSubmit={() => {
              setShowForm(false);
              setNotice(`Data ${config.title.toLowerCase()} berhasil disimpan sebagai draft.`);
            }}
          />
        )}
      </Dialog>
    </div>
  );
}

function RequestStockForm({ form, onSubmit, onClose }: { form: ReturnType<typeof useForm<RequestForm>>; onSubmit: (values: RequestForm) => void; onClose: () => void }) {
  return <form className="grid gap-4" onSubmit={form.handleSubmit(onSubmit)}><p className="text-xs leading-relaxed text-muted">Saran D1 dihitung dari kebutuhan operasional besok dan masih dapat diubah sebelum dikirim.</p><label className="space-y-1.5 text-sm font-medium text-ink">Bahan<select {...form.register("item")} className="mt-1 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal"><option>Ayam fillet</option><option>Beras premium</option><option>Minyak goreng</option><option>Cabai rawit</option></select>{form.formState.errors.item && <span className="block text-xs text-danger-ink">{form.formState.errors.item.message}</span>}</label><label className="space-y-1.5 text-sm font-medium text-ink">Jumlah D1 (satuan)<Input type="number" {...form.register("quantity")} className="mt-1" />{form.formState.errors.quantity && <span className="block text-xs text-danger-ink">{form.formState.errors.quantity.message}</span>}</label><label className="space-y-1.5 text-sm font-medium text-ink">Catatan opsional<Input {...form.register("note")} placeholder="Contoh: stok untuk promo Jumat" className="mt-1" /></label><div className="flex justify-end gap-2 pt-2"><Button type="button" variant="secondary" onClick={onClose}>Batal</Button><Button type="submit"><Send className="h-4 w-4" /> Kirim untuk approval</Button></div></form>;
}

type ActionField = { label: string; placeholder: string; type?: "text" | "number" | "date" };

const ACTION_FIELDS: Partial<Record<OperationsSection, ActionField[]>> = {
  receiving: [
    { label: "Nomor PO", placeholder: "PO-0182" },
    { label: "Jumlah diterima", placeholder: "0", type: "number" },
    { label: "Kondisi barang", placeholder: "Baik / rusak sebagian" },
    { label: "Catatan selisih", placeholder: "Tuliskan selisih atau retur" },
  ],
  "supplier-orders": [
    { label: "Supplier approved", placeholder: "Segar Jaya" },
    { label: "Bahan segar", placeholder: "Ayam fillet" },
    { label: "Jumlah", placeholder: "0", type: "number" },
    { label: "Tanggal kirim", placeholder: "", type: "date" },
  ],
  opname: [
    { label: "Item bahan", placeholder: "Ayam fillet" },
    { label: "Stok sistem", placeholder: "0", type: "number" },
    { label: "Hitung fisik", placeholder: "0", type: "number" },
    { label: "Alasan selisih", placeholder: "Wajib bila ada selisih" },
  ],
  shipments: [
    { label: "Permintaan disetujui", placeholder: "REQ-0247" },
    { label: "Gudang asal", placeholder: "Gudang Pusat" },
    { label: "Tanggal kirim", placeholder: "", type: "date" },
  ],
  "purchase-orders": [
    { label: "Supplier", placeholder: "Supplier Makmur" },
    { label: "Item PO", placeholder: "Beras premium, minyak" },
    { label: "Nilai PO", placeholder: "0", type: "number" },
    { label: "Jatuh tempo", placeholder: "", type: "date" },
  ],
  expenses: [
    { label: "Kategori", placeholder: "Transport operasional" },
    { label: "Tanggal", placeholder: "", type: "date" },
    { label: "Nominal rupiah", placeholder: "0", type: "number" },
    { label: "Keterangan", placeholder: "Detail pengeluaran" },
  ],
  "master-menu": [
    { label: "Nama menu", placeholder: "Ayam Geprek Original" },
    { label: "Kategori", placeholder: "Paket" },
    { label: "Harga rupiah", placeholder: "18000", type: "number" },
    { label: "Level pedas", placeholder: "Original / sedang / pedas" },
  ],
  "master-items": [
    { label: "Nama bahan", placeholder: "Ayam fillet" },
    { label: "Satuan", placeholder: "kg" },
    { label: "Minimum stok", placeholder: "80", type: "number" },
    { label: "Komposisi BOM", placeholder: "Pilih menu dan takaran" },
  ],
  "master-org": [
    { label: "Nama entitas", placeholder: "Cabang baru" },
    { label: "Kode", placeholder: "BR-004" },
    { label: "Area", placeholder: "Jakarta" },
    { label: "Gudang terkait", placeholder: "Gudang cabang" },
  ],
  suppliers: [
    { label: "Nama supplier", placeholder: "Nama perusahaan" },
    { label: "Kategori bahan", placeholder: "Bahan segar" },
    { label: "Cabang layanan", placeholder: "Kemang, Tebet" },
    { label: "Catatan usulan", placeholder: "Alasan dan dokumen pendukung" },
  ],
};

function OperationsActionForm({ section, onClose, onSubmit }: { section: OperationsSection; onClose: () => void; onSubmit: () => void }) {
  const fields = ACTION_FIELDS[section] ?? [
    { label: "Judul transaksi", placeholder: "Masukkan judul" },
    { label: "Nilai", placeholder: "0", type: "number" as const },
    { label: "Tanggal", placeholder: "", type: "date" as const },
  ];
  const [values, setValues] = useState<Record<string, string>>({});

  return <form className="grid gap-4" onSubmit={(event) => { event.preventDefault(); onSubmit(); }}>
    <p className="text-xs leading-relaxed text-muted">Data disimpan sebagai draft sampai dikirim ke workflow terkait.</p>
    <div className="grid gap-4 md:grid-cols-2">{fields.map((field) => <label key={field.label} className="space-y-1.5 text-sm font-medium text-ink">{field.label}<Input required type={field.type ?? "text"} placeholder={field.placeholder} value={values[field.label] ?? ""} onChange={(event) => setValues((current) => ({ ...current, [field.label]: event.target.value }))} className="mt-1" /></label>)}</div>
    <div className="flex justify-end gap-2 pt-2"><Button type="button" variant="secondary" onClick={onClose}>Batal</Button><Button type="submit"><Check className="h-4 w-4" /> Simpan draft</Button></div>
  </form>;
}

function AlertRow({ title, detail, tone }: { title: string; detail: string; tone: "danger" | "warning" }) {
  return <div className="flex gap-3 rounded-control border border-border p-3"><span className={cn("mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full", tone === "danger" ? "bg-danger-soft text-danger-ink" : "bg-warning-soft text-warning-ink")}><AlertTriangle className="h-4 w-4" /></span><div><p className="text-sm font-semibold text-ink">{title}</p><p className="mt-0.5 text-xs text-muted">{detail}</p></div></div>;
}

function QuickLink({ to, icon: Icon, label }: { to: string; icon: typeof Package; label: string }) {
  return <Link to={to} className="flex items-center gap-3 rounded-control border border-border px-3 py-2.5 text-sm font-semibold text-ink-2 hover:bg-surface-2"><Icon className="h-4 w-4 text-brand" />{label}<ArrowUpRight className="ml-auto h-4 w-4 text-muted" /></Link>;
}
