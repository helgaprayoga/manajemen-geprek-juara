import {
  AlertTriangle,
  ArrowDownToLine,
  BarChart3,
  Boxes,
  Building2,
  Check,
  ChevronDown,
  CircleDollarSign,
  Clock3,
  Download,
  FileWarning,
  PackageCheck,
  RefreshCw,
  Truck,
} from "lucide-react";
import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

type ReportView = "sales" | "stock" | "exceptions" | "food-cost" | "branches" | "suppliers" | "profit-loss";
type Period = "Harian" | "Mingguan" | "Bulanan";
type Dimension = "Menu" | "Cabang" | "Area";

const SALES = [
  { label: "Sen", revenue: 6.2, transactions: 164 },
  { label: "Sel", revenue: 7.1, transactions: 182 },
  { label: "Rab", revenue: 6.8, transactions: 174 },
  { label: "Kam", revenue: 7.5, transactions: 193 },
  { label: "Jum", revenue: 8.4, transactions: 224 },
  { label: "Sab", revenue: 9.2, transactions: 238 },
  { label: "Min", revenue: 8.6, transactions: 211 },
];

const STOCK = [
  { item: "Ayam fillet", branch: "Kemang", current: "42 kg", minimum: "80 kg", expiry: "3 hari", status: "Kritis" },
  { item: "Cabai rawit", branch: "Kemang", current: "18 kg", minimum: "12 kg", expiry: "3 hari", status: "Perhatian" },
  { item: "Beras premium", branch: "Tebet", current: "146 kg", minimum: "100 kg", expiry: "18 hari", status: "Aman" },
  { item: "Minyak goreng", branch: "Kemang", current: "82 L", minimum: "60 L", expiry: "25 hari", status: "Aman" },
  { item: "Keju cheddar", branch: "Dago", current: "11 kg", minimum: "8 kg", expiry: "6 hari", status: "Perhatian" },
];

const EXCEPTIONS = [
  { title: "Ayam fillet di bawah minimum", detail: "Cabang Kemang · 42 kg dari minimum 80 kg", severity: "Kritis", time: "4 menit lalu" },
  { title: "Void transaksi meningkat", detail: "Cabang Tebet · 7 void dari 184 transaksi minggu ini", severity: "Perhatian", time: "1 jam lalu" },
  { title: "Selisih penerimaan supplier", detail: "PO-0182 · 4% item kurang dari dokumen kirim", severity: "Perhatian", time: "3 jam lalu" },
  { title: "Food cost cabang Dago membaik", detail: "Turun 2,1 pp dibanding periode sebelumnya", severity: "Positif", time: "Kemarin" },
];

const FOOD_COST = [
  { name: "Kemang", cost: 31.8, revenue: "Rp 18,4 jt", color: "var(--chart-red)" },
  { name: "Tebet", cost: 29.4, revenue: "Rp 16,1 jt", color: "var(--chart-blue)" },
  { name: "Dago", cost: 27.2, revenue: "Rp 14,1 jt", color: "var(--chart-green)" },
];

const BRANCHES = [
  { rank: 1, name: "Kemang", area: "Jakarta", revenue: 18.4, foodCost: 31.8, returns: 1.4 },
  { rank: 2, name: "Tebet", area: "Jakarta", revenue: 16.1, foodCost: 29.4, returns: 0.9 },
  { rank: 3, name: "Dago", area: "Bandung", revenue: 14.1, foodCost: 27.2, returns: 1.1 },
];

const SUPPLIERS = [
  { name: "Segar Jaya", deliveries: "24 / 25", accuracy: 96, variance: "1,2%", returns: "0,8%", status: "Sehat" },
  { name: "Supplier Makmur", deliveries: "18 / 22", accuracy: 82, variance: "4,1%", returns: "2,4%", status: "Perhatian" },
  { name: "Nusantara Fresh", deliveries: "14 / 14", accuracy: 100, variance: "0,4%", returns: "0,2%", status: "Sehat" },
];

const REPORT_TABS: { value: ReportView; label: string }[] = [
  { value: "sales", label: "Penjualan" },
  { value: "stock", label: "Stok" },
  { value: "exceptions", label: "Pengecualian" },
  { value: "food-cost", label: "Food cost" },
  { value: "branches", label: "Perbandingan cabang" },
  { value: "suppliers", label: "Performa supplier" },
  { value: "profit-loss", label: "Laba rugi" },
];

function formatMillion(value: number) {
  return `Rp ${value.toFixed(1).replace(".", ",")} jt`;
}

function statusVariant(status: string) {
  if (status === "Aman" || status === "Sehat" || status === "Positif") return "success" as const;
  if (status === "Kritis") return "danger" as const;
  return "warning" as const;
}

function downloadCsv(view: ReportView) {
  const rows = view === "sales" ? [["Periode", "Omzet (jt)", "Transaksi"], ...SALES.map((row) => [row.label, row.revenue, row.transactions])] : view === "stock" ? [["Item", "Cabang", "Stok", "Minimum", "Kedaluwarsa", "Status"], ...STOCK.map((row) => [row.item, row.branch, row.current, row.minimum, row.expiry, row.status])] : [["Laporan", "Nilai"], [REPORT_TABS.find((tab) => tab.value === view)?.label ?? view, "Snapshot MIS"]];
  const csv = rows.map((row) => row.map((value) => `"${String(value).replaceAll('"', '""')}"`).join(",")).join("\n");
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `geprek-juara-${view}-2026-11-30.csv`;
  link.click();
  URL.revokeObjectURL(url);
}

export function ReportsPage() {
  const [view, setView] = useState<ReportView>("sales");
  const [period, setPeriod] = useState<Period>("Mingguan");
  const [dimension, setDimension] = useState<Dimension>("Cabang");
  const [branch, setBranch] = useState("Semua cabang");
  const [branchSort, setBranchSort] = useState<"revenue" | "foodCost" | "returns">("revenue");
  const sortedBranches = [...BRANCHES].sort((a, b) => b[branchSort] - a[branchSort]);
  const title = REPORT_TABS.find((tab) => tab.value === view)?.label ?? "Laporan";

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">MIS · Management Information</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Laporan {title.toLowerCase()}</h1><p className="mt-2 max-w-2xl text-sm text-muted">Snapshot operasional dari database MIS, bukan pembacaan langsung dari TPS.</p></div>
        <Button variant="secondary" onClick={() => downloadCsv(view)}><Download className="h-4 w-4" /> Ekspor CSV</Button>
      </header>

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-system border border-border bg-surface-2 px-4 py-3"><div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-chart-green" /><span className="text-sm font-semibold text-ink">Data MIS tersinkron</span><Badge variant="success">Read-only snapshot</Badge></div><span className="flex items-center gap-2 text-xs text-muted-2"><Clock3 className="h-3.5 w-3.5" /> Sinkron terakhir: 30 Nov 2026, 09.42 WIB</span></div>

      <div className="flex flex-wrap gap-2 border-b border-border pb-3" role="tablist" aria-label="Jenis laporan MIS">{REPORT_TABS.map((tab) => <Button key={tab.value} role="tab" aria-selected={view === tab.value} size="sm" variant={view === tab.value ? "primary" : "secondary"} onClick={() => setView(tab.value)}>{tab.label}</Button>)}</div>

      <Card><CardContent className="flex flex-wrap items-end gap-3 p-4"><label className="text-xs font-semibold text-muted">Periode<select value={period} onChange={(event) => setPeriod(event.target.value as Period)} className="mt-1 block h-10 min-w-32 rounded-control border border-border-strong bg-surface px-3 text-sm font-medium text-ink"><option>Harian</option><option>Mingguan</option><option>Bulanan</option></select></label><label className="text-xs font-semibold text-muted">Dimensi<select value={dimension} onChange={(event) => setDimension(event.target.value as Dimension)} className="mt-1 block h-10 min-w-32 rounded-control border border-border-strong bg-surface px-3 text-sm font-medium text-ink"><option>Menu</option><option>Cabang</option><option>Area</option></select></label><label className="text-xs font-semibold text-muted">Scope cabang<select value={branch} onChange={(event) => setBranch(event.target.value)} className="mt-1 block h-10 min-w-44 rounded-control border border-border-strong bg-surface px-3 text-sm font-medium text-ink"><option>Semua cabang</option><option>Cabang Kemang</option><option>Cabang Tebet</option><option>Cabang Dago</option></select></label><div className="ml-auto flex items-center gap-2 text-xs text-muted-2"><RefreshCw className="h-3.5 w-3.5" /> {period} · {dimension} · {branch}</div></CardContent></Card>

      {view === "sales" && <SalesReport period={period} />}
      {view === "stock" && <StockReport />}
      {view === "exceptions" && <ExceptionsReport />}
      {view === "food-cost" && <FoodCostReport />}
      {view === "branches" && <BranchReport sort={branchSort} onSortChange={setBranchSort} rows={sortedBranches} />}
      {view === "suppliers" && <SupplierReport />}
      {view === "profit-loss" && <ProfitLossReport />}
    </div>
  );
}

function SalesReport({ period }: { period: Period }) {
  return <><div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"><Metric label={`Omzet ${period.toLowerCase()}`} value="Rp 53,8 jt" hint="+8,4% vs periode sebelumnya" icon={CircleDollarSign} variant="success" /><Metric label="Total transaksi" value="1.386" hint="+6,2% dari periode sebelumnya" icon={BarChart3} variant="brand" /><Metric label="Rata-rata transaksi" value="Rp 38.820" hint="Stabil dalam target" icon={PackageCheck} variant="neutral" /></div><div className="grid gap-5 xl:grid-cols-[1.5fr_1fr]"><Card><CardHeader><div><CardTitle>Tren penjualan</CardTitle><p className="mt-1 text-xs text-muted">Omzet dalam juta rupiah · 30 Nov 2026</p></div><Badge variant="brand">{period}</Badge></CardHeader><CardContent><div className="h-64"><ResponsiveContainer width="100%" height="100%"><BarChart data={SALES} barCategoryGap="24%"><CartesianGrid vertical={false} stroke="var(--border)" /><XAxis dataKey="label" axisLine={false} tickLine={false} tick={{ fill: "var(--muted-2)", fontSize: 11 }} /><YAxis axisLine={false} tickLine={false} tick={{ fill: "var(--muted-2)", fontSize: 11 }} tickFormatter={(value) => `${value} jt`} /><Tooltip formatter={(value) => [`Rp ${Number(value).toFixed(1)} jt`, "Omzet"]} /><Bar dataKey="revenue" fill="var(--chart-red)" radius={[6, 6, 2, 2]} /></BarChart></ResponsiveContainer></div></CardContent></Card><Card><CardHeader><div><CardTitle>Top menu</CardTitle><p className="mt-1 text-xs text-muted">Kontribusi omzet periode aktif</p></div><UtensilIcon /></CardHeader><CardContent className="space-y-4"><ProgressRow label="Ayam Geprek Original" value="Rp 14,8 jt" percent="27,5%" width="88%" color="bg-chart-red" /><ProgressRow label="Ayam Geprek Keju" value="Rp 10,6 jt" percent="19,7%" width="64%" color="bg-chart-blue" /><ProgressRow label="Kulit Crispy" value="Rp 7,4 jt" percent="13,8%" width="45%" color="bg-chart-amber" /><ProgressRow label="Paket Hemat Juara" value="Rp 6,1 jt" percent="11,3%" width="37%" color="bg-chart-green" /></CardContent></Card></div><Card><CardHeader><CardTitle>Ringkasan penjualan per periode</CardTitle></CardHeader><CardContent><Table><TableHeader><TableRow><TableHead>Periode</TableHead><TableHead className="text-right">Omzet</TableHead><TableHead className="text-right">Transaksi</TableHead><TableHead className="text-right">Rata-rata</TableHead><TableHead>Status</TableHead></TableRow></TableHeader><TableBody>{SALES.map((row) => <TableRow key={row.label}><TableCell className="font-semibold text-ink">{row.label}, 24 Nov</TableCell><TableCell className="text-right tabular font-semibold text-ink">{formatMillion(row.revenue)}</TableCell><TableCell className="text-right tabular">{row.transactions}</TableCell><TableCell className="text-right tabular">Rp 37.800</TableCell><TableCell><Badge variant="success"><Check className="h-3 w-3" /> Lengkap</Badge></TableCell></TableRow>)}</TableBody></Table></CardContent></Card></>;
}

function StockReport() {
  return <><div className="grid gap-4 sm:grid-cols-4"><Metric label="Item dipantau" value="126" hint="3 cabang dalam scope" icon={Boxes} variant="brand" /><Metric label="Di bawah minimum" value="2" hint="Perlu replenishment" icon={AlertTriangle} variant="danger" /><Metric label="Mendekati kedaluwarsa" value="3" hint="Dalam 7 hari" icon={Clock3} variant="warning" /><Metric label="Nilai persediaan" value="Rp 48,6 jt" hint="Snapshot terakhir" icon={CircleDollarSign} variant="neutral" /></div><Card><CardHeader><div><CardTitle>Posisi stok terkini</CardTitle><p className="mt-1 text-xs text-muted">Item cabang sendiri dengan batas minimum dan usia simpan.</p></div><Badge variant="neutral">MIS snapshot</Badge></CardHeader><CardContent><Table><TableHeader><TableRow><TableHead>Item</TableHead><TableHead>Cabang</TableHead><TableHead className="text-right">Stok</TableHead><TableHead className="text-right">Minimum</TableHead><TableHead>Kedaluwarsa</TableHead><TableHead>Status</TableHead></TableRow></TableHeader><TableBody>{STOCK.map((row) => <TableRow key={`${row.item}-${row.branch}`}><TableCell className="font-semibold text-ink">{row.item}</TableCell><TableCell>{row.branch}</TableCell><TableCell className="text-right tabular font-semibold text-ink">{row.current}</TableCell><TableCell className="text-right tabular">{row.minimum}</TableCell><TableCell>{row.expiry}</TableCell><TableCell><Badge variant={statusVariant(row.status)}>{row.status}</Badge></TableCell></TableRow>)}</TableBody></Table></CardContent></Card></>;
}

function ExceptionsReport() {
  return <><div className="grid gap-4 sm:grid-cols-3"><Metric label="Total pengecualian" value="4" hint="2 membutuhkan tindakan" icon={FileWarning} variant="warning" /><Metric label="Kritis" value="1" hint="Harus ditangani hari ini" icon={AlertTriangle} variant="danger" /><Metric label="Membaik" value="1" hint="Dibanding periode lalu" icon={Check} variant="success" /></div><Card><CardHeader><div><CardTitle>Daftar pengecualian</CardTitle><p className="mt-1 text-xs text-muted">Sinyal yang menyimpang dari ambang operasional MIS.</p></div><Button size="sm" variant="secondary">Tandai ditinjau</Button></CardHeader><CardContent className="space-y-1">{EXCEPTIONS.map((item) => <div key={item.title} className="flex flex-wrap items-start gap-4 border-b border-border py-4 last:border-0"><span className={`mt-1 h-2.5 w-2.5 shrink-0 rounded-full ${item.severity === "Kritis" ? "bg-chart-red" : item.severity === "Positif" ? "bg-chart-green" : "bg-chart-amber"}`} /><div className="min-w-0 flex-1"><div className="flex flex-wrap items-center gap-2"><p className="font-semibold text-ink">{item.title}</p><Badge variant={statusVariant(item.severity)}>{item.severity}</Badge></div><p className="mt-1 text-sm text-muted">{item.detail}</p><p className="mt-1 text-xs text-muted-2">{item.time}</p></div><Button size="sm" variant="ghost">Detail</Button></div>)}</CardContent></Card></>;
}

function FoodCostReport() {
  return <><div className="grid gap-4 sm:grid-cols-3"><Metric label="Food cost gabungan" value="29,6%" hint="-1,4 pp vs bulan lalu" icon={CircleDollarSign} variant="success" /><Metric label="Target periode" value="≤ 32%" hint="Masih dalam target" icon={Check} variant="brand" /><Metric label="Pemakaian bahan" value="Rp 14,3 jt" hint="Dibanding penjualan Rp 48,6 jt" icon={Boxes} variant="neutral" /></div><div className="grid gap-5 xl:grid-cols-[1.1fr_.9fr]"><Card><CardHeader><CardTitle>Food cost per cabang</CardTitle></CardHeader><CardContent className="space-y-5">{FOOD_COST.map((row) => <div key={row.name}><div className="flex justify-between gap-3 text-sm"><span className="font-semibold text-ink">{row.name}</span><span className="tabular text-muted">{row.cost}% · {row.revenue}</span></div><div className="mt-2 h-2 overflow-hidden rounded-pill bg-surface-2"><div className="h-full rounded-pill" style={{ width: `${row.cost * 2.4}%`, backgroundColor: row.color }} /></div></div>)}<div className="border-t border-border pt-4"><div className="flex justify-between"><span className="text-sm text-muted">Rata-rata gabungan</span><span className="font-display text-lg font-bold tabular text-ink">29,6%</span></div></div></CardContent></Card><Card><CardHeader><CardTitle>Komposisi biaya</CardTitle></CardHeader><CardContent><div className="h-56"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={[{ name: "Ayam", value: 42 }, { name: "Bumbu", value: 24 }, { name: "Karbohidrat", value: 19 }, { name: "Lainnya", value: 15 }]} dataKey="value" nameKey="name" innerRadius={55} outerRadius={82} paddingAngle={3}>{["var(--chart-red)", "var(--chart-amber)", "var(--chart-blue)", "var(--chart-green)"].map((color) => <Cell key={color} fill={color} />)}</Pie><Tooltip formatter={(value) => [`${value}%`, "Proporsi"]} /></PieChart></ResponsiveContainer></div><div className="flex flex-wrap justify-center gap-3 text-xs text-muted">{["Ayam 42%", "Bumbu 24%", "Karbohidrat 19%", "Lainnya 15%"].map((label) => <span key={label}>{label}</span>)}</div></CardContent></Card></div></>;
}

function BranchReport({ sort, onSortChange, rows }: { sort: "revenue" | "foodCost" | "returns"; onSortChange: (value: "revenue" | "foodCost" | "returns") => void; rows: typeof BRANCHES }) {
  return <><div className="grid gap-4 sm:grid-cols-3"><Metric label="Cabang dalam scope" value="3" hint="Jakarta dan Bandung" icon={Building2} variant="brand" /><Metric label="Omzet tertinggi" value="Kemang" hint="Rp 18,4 jt periode ini" icon={CircleDollarSign} variant="success" /><Metric label="Food cost terbaik" value="Dago" hint="27,2% periode ini" icon={PackageCheck} variant="neutral" /></div><Card><CardHeader><div><CardTitle>Ranking perbandingan cabang</CardTitle><p className="mt-1 text-xs text-muted">Urutkan berdasarkan metrik untuk membandingkan performa scope.</p></div><label className="text-xs font-semibold text-muted">Urutkan<select value={sort} onChange={(event) => onSortChange(event.target.value as typeof sort)} className="ml-2 h-9 rounded-control border border-border-strong bg-surface px-2 text-sm text-ink"><option value="revenue">Omzet</option><option value="foodCost">Food cost</option><option value="returns">Retur</option></select></label></CardHeader><CardContent><Table><TableHeader><TableRow><TableHead>Rank</TableHead><TableHead>Cabang</TableHead><TableHead>Area</TableHead><TableHead className="text-right">Omzet</TableHead><TableHead className="text-right">Food cost</TableHead><TableHead className="text-right">Retur</TableHead></TableRow></TableHeader><TableBody>{rows.map((row, index) => <TableRow key={row.name}><TableCell className="font-display font-bold text-ink">#{index + 1}</TableCell><TableCell className="font-semibold text-ink">{row.name}</TableCell><TableCell>{row.area}</TableCell><TableCell className="text-right tabular font-semibold text-ink">{formatMillion(row.revenue)}</TableCell><TableCell className="text-right tabular">{row.foodCost}%</TableCell><TableCell className="text-right tabular">{row.returns}%</TableCell></TableRow>)}</TableBody></Table></CardContent></Card></>;
}

function SupplierReport() {
  return <><div className="grid gap-4 sm:grid-cols-3"><Metric label="Supplier dipantau" value="8" hint="3 aktif periode ini" icon={Truck} variant="brand" /><Metric label="Ketepatan kirim" value="92,4%" hint="+2,8 pp vs periode lalu" icon={Check} variant="success" /><Metric label="Rata-rata retur" value="1,1%" hint="Target ≤ 2%" icon={ArrowDownToLine} variant="neutral" /></div><Card><CardHeader><div><CardTitle>Performa supplier</CardTitle><p className="mt-1 text-xs text-muted">Ketepatan pengiriman, selisih penerimaan, dan retur.</p></div><Button size="sm" variant="secondary"><ChevronDown className="h-4 w-4" /> Semua status</Button></CardHeader><CardContent><Table><TableHeader><TableRow><TableHead>Supplier</TableHead><TableHead>Pengiriman tepat</TableHead><TableHead className="text-right">Ketepatan</TableHead><TableHead className="text-right">Selisih</TableHead><TableHead className="text-right">Retur</TableHead><TableHead>Status</TableHead></TableRow></TableHeader><TableBody>{SUPPLIERS.map((row) => <TableRow key={row.name}><TableCell className="font-semibold text-ink">{row.name}</TableCell><TableCell>{row.deliveries}</TableCell><TableCell className="text-right tabular font-semibold text-ink">{row.accuracy}%</TableCell><TableCell className="text-right tabular">{row.variance}</TableCell><TableCell className="text-right tabular">{row.returns}</TableCell><TableCell><Badge variant={row.status === "Sehat" ? "success" : "warning"}>{row.status}</Badge></TableCell></TableRow>)}</TableBody></Table></CardContent></Card></>;
}

function ProfitLossReport() {
  const rows = [{ label: "Pendapatan penjualan", value: "Rp 48.600.000", positive: true }, { label: "Food cost", value: "- Rp 14.300.000", positive: false }, { label: "Biaya operasional", value: "- Rp 8.250.000", positive: false }];
  return <><div className="grid gap-4 sm:grid-cols-4"><Metric label="Pendapatan" value="Rp 48,6 jt" hint="Periode November" icon={CircleDollarSign} variant="brand" /><Metric label="Food cost" value="Rp 14,3 jt" hint="29,6% dari pendapatan" icon={Boxes} variant="warning" /><Metric label="Biaya operasional" value="Rp 8,25 jt" hint="17,0% dari pendapatan" icon={Building2} variant="neutral" /><Metric label="Laba operasional" value="Rp 26,05 jt" hint="Margin 53,6%" icon={Check} variant="success" /></div><Card><CardHeader><div><CardTitle>Laba rugi ringkas</CardTitle><p className="mt-1 text-xs text-muted">Pendapatan dikurangi food cost dan biaya operasional.</p></div><Badge variant="success">Konsisten dengan EIS</Badge></CardHeader><CardContent><div className="space-y-1">{rows.map((row) => <div key={row.label} className="flex items-center justify-between border-b border-border py-4 last:border-0"><span className="text-sm text-ink-2">{row.label}</span><span className={`font-display text-base font-bold tabular ${row.positive ? "text-ink" : "text-muted"}`}>{row.value}</span></div>)}<div className="mt-3 flex items-center justify-between rounded-card bg-success-soft px-4 py-4"><span className="font-semibold text-success-ink">Laba operasional</span><span className="font-display text-xl font-bold tabular text-success-ink">Rp 26.050.000</span></div></div></CardContent></Card></>;
}

function Metric({ label, value, hint, icon: Icon, variant }: { label: string; value: string; hint: string; icon: typeof CircleDollarSign; variant: "brand" | "success" | "warning" | "danger" | "neutral" }) {
  const iconClass = variant === "success" ? "bg-success-soft text-success-ink" : variant === "warning" ? "bg-warning-soft text-warning-ink" : variant === "danger" ? "bg-danger-soft text-danger-ink" : variant === "brand" ? "bg-brand-soft text-brand" : "bg-surface-2 text-muted";
  return <Card><CardContent className="flex min-w-0 items-start gap-2 p-3 sm:gap-2.5 sm:p-4"><span className={`grid h-8 w-8 shrink-0 place-items-center rounded-control ${iconClass}`}><Icon className="h-4 w-4" /></span><div className="min-w-0 flex-1"><p className="text-[11px] text-muted sm:text-xs">{label}</p><p className="mt-1 whitespace-nowrap font-display text-base font-bold tabular text-ink sm:text-lg">{value}</p><p className="mt-1 text-[11px] leading-4 text-muted-2 sm:text-xs sm:leading-5">{hint}</p></div></CardContent></Card>;
}

function ProgressRow({ label, value, percent, width, color }: { label: string; value: string; percent: string; width: string; color: string }) {
  return <div><div className="flex justify-between gap-3 text-sm"><span className="truncate font-semibold text-ink">{label}</span><span className="shrink-0 tabular text-muted">{value}</span></div><div className="mt-2 h-2 overflow-hidden rounded-pill bg-surface-2"><div className={`h-full rounded-pill ${color}`} style={{ width }} /></div><p className="mt-1 text-right text-xs text-muted-2">{percent}</p></div>;
}

function UtensilIcon() {
  return <span className="grid h-8 w-8 place-items-center rounded-control bg-surface-2 text-muted"><PackageCheck className="h-4 w-4" /></span>;
}
