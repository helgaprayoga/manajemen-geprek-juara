import {
  AlertTriangle,
  ArrowRight,
  Check,
  CircleHelp,
  CircleDollarSign,
  Factory,
  Gauge,
  PackageCheck,
  RefreshCw,
  Save,
  Settings2,
  Sparkles,
  Target,
  TrendingUp,
  Users,
} from "lucide-react";
import { useState } from "react";
import {
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

type View = "replenishment" | "suppliers" | "what-if" | "menu-analysis" | "parameters";

const RECOMMENDATIONS = [
  { item: "Ayam fillet", current: "42 kg", demand: "68 kg", suggested: 80, unit: "kg", reason: "Demand 7 hari naik 12%; stok berada di bawah minimum." },
  { item: "Cabai rawit", current: "18 kg", demand: "20 kg", suggested: 25, unit: "kg", reason: "Buffer 5 kg untuk akhir pekan dan lead time 1 hari." },
  { item: "Beras premium", current: "146 kg", demand: "112 kg", suggested: 0, unit: "kg", reason: "Stok aman; tidak perlu diajukan pada periode ini." },
  { item: "Minyak goreng", current: "82 L", demand: "74 L", suggested: 20, unit: "L", reason: "Replenishment kecil menjaga stok di atas safety stock." },
];

const SUPPLIERS = [
  { name: "Nusantara Fresh", delivery: 100, quality: 96, price: 82, capacity: 90, total: 92.4 },
  { name: "Segar Jaya", delivery: 96, quality: 94, price: 86, capacity: 88, total: 91.1 },
  { name: "Supplier Makmur", delivery: 82, quality: 88, price: 95, capacity: 80, total: 86.8 },
];

const MENU_QUADRANTS = [
  { name: "Ayam Geprek Original", x: 86, y: 72, quadrant: "Star" },
  { name: "Ayam Geprek Keju", x: 72, y: 68, quadrant: "Star" },
  { name: "Kulit Crispy", x: 78, y: 42, quadrant: "Volume" },
  { name: "Paket Hemat Juara", x: 45, y: 55, quadrant: "Potential" },
  { name: "Es Teh Manis", x: 62, y: 28, quadrant: "Volume" },
  { name: "Sambal Matah", x: 28, y: 35, quadrant: "Review" },
];

const TABS: { value: View; label: string }[] = [
  { value: "replenishment", label: "Replenishment bahan" },
  { value: "suppliers", label: "Ranking supplier" },
  { value: "what-if", label: "Simulasi what-if" },
  { value: "menu-analysis", label: "Analisis menu" },
  { value: "parameters", label: "Parameter DSS" },
];

export function DecisionPage() {
  const [view, setView] = useState<View>("replenishment");
  const [notice, setNotice] = useState<string | null>(null);
  return <div className="space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">DSS · Decision Support</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Rekomendasi keputusan</h1><p className="mt-2 max-w-2xl text-sm text-muted">DSS menghitung sinyal dan alternatif. Keputusan tetap berada di tangan manajer.</p></div><Badge variant="brand"><Sparkles className="h-3.5 w-3.5" /> Human-in-the-loop</Badge></header>
    {notice && <div className="flex items-center justify-between gap-3 rounded-control border border-success-ink/20 bg-success-soft px-4 py-3 text-sm text-success-ink"><span className="flex items-center gap-2"><Check className="h-4 w-4" /> {notice}</span><button type="button" onClick={() => setNotice(null)} className="font-semibold hover:underline">Tutup</button></div>}
    <div className="flex flex-wrap gap-2 border-b border-border pb-3" role="tablist" aria-label="Modul DSS">{TABS.map((tab) => <Button key={tab.value} role="tab" aria-selected={view === tab.value} size="sm" variant={view === tab.value ? "primary" : "secondary"} onClick={() => setView(tab.value)}>{tab.label}</Button>)}</div>
    {view === "replenishment" && <Replenishment onNotice={setNotice} />}
    {view === "suppliers" && <SupplierRanking onNotice={setNotice} />}
    {view === "what-if" && <WhatIfSimulation />}
    {view === "menu-analysis" && <MenuAnalysis />}
    {view === "parameters" && <ParameterPanel onNotice={setNotice} />}
  </div>;
}

function Replenishment({ onNotice }: { onNotice: (message: string) => void }) {
  const [leadTime, setLeadTime] = useState(2);
  const [horizon, setHorizon] = useState(7);
  const [safety, setSafety] = useState(15);
  const [quantities, setQuantities] = useState(() => RECOMMENDATIONS.map((row) => row.suggested));
  return <><div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"><Metric icon={PackageCheck} label="Bahan perlu tindakan" value="3" hint="Dari 4 bahan yang dianalisis" variant="warning" /><Metric icon={TrendingUp} label="Estimasi nilai order" value="Rp 8,2 jt" hint="Sebelum approval" variant="brand" /><Metric icon={Gauge} label="Confidence model" value="87%" hint="Data 30 hari terakhir" variant="success" /></div><div className="grid gap-5 xl:grid-cols-[.78fr_1.22fr]"><Card><CardHeader><div><CardTitle>Parameter perhitungan</CardTitle><p className="mt-1 text-xs text-muted">Atur asumsi sebelum melihat saran jumlah.</p></div><Settings2 className="h-5 w-5 text-muted" /></CardHeader><CardContent className="space-y-4"><label className="block text-sm font-semibold text-ink">Lead time supplier<span className="mt-1 flex items-center gap-2"><Input type="number" min="1" value={leadTime} onChange={(event) => setLeadTime(Number(event.target.value))} /><span className="text-xs font-normal text-muted">hari</span></span></label><label className="block text-sm font-semibold text-ink">Horizon kebutuhan<span className="mt-1 flex items-center gap-2"><Input type="number" min="1" value={horizon} onChange={(event) => setHorizon(Number(event.target.value))} /><span className="text-xs font-normal text-muted">hari</span></span></label><label className="block text-sm font-semibold text-ink">Safety stock<span className="mt-1 flex items-center gap-2"><Input type="number" min="0" value={safety} onChange={(event) => setSafety(Number(event.target.value))} /><span className="text-xs font-normal text-muted">%</span></span></label><div className="rounded-control bg-surface-2 p-3 text-xs leading-5 text-muted"><CircleHelp className="mr-1 inline h-3.5 w-3.5 text-brand" /> Model memakai penjualan {horizon} hari, lead time {leadTime} hari, dan safety stock {safety}%.</div></CardContent></Card><Card><CardHeader><div><CardTitle>Saran jumlah pesanan</CardTitle><p className="mt-1 text-xs text-muted">Ubah jumlah sebelum dikirim ke form permintaan stok.</p></div><Badge variant="warning">Review manual</Badge></CardHeader><CardContent className="space-y-2">{RECOMMENDATIONS.map((row, index) => <div key={row.item} className="grid gap-3 border-b border-border py-4 last:border-0 md:grid-cols-[1.1fr_.7fr_.7fr_120px]"><div><p className="font-semibold text-ink">{row.item}</p><p className="mt-1 text-xs leading-5 text-muted">{row.reason}</p></div><div><p className="text-[11px] uppercase tracking-wide text-muted-2">Stok</p><p className="mt-1 text-sm font-semibold tabular text-ink">{row.current}</p></div><div><p className="text-[11px] uppercase tracking-wide text-muted-2">Kebutuhan</p><p className="mt-1 text-sm font-semibold tabular text-ink">{row.demand}</p></div><label className="text-[11px] font-semibold uppercase tracking-wide text-muted-2">Saran<input type="number" min="0" value={quantities[index]} onChange={(event) => setQuantities((current) => current.map((value, itemIndex) => itemIndex === index ? Number(event.target.value) : value))} className="mt-1 h-9 w-full rounded-control border border-border-strong bg-surface px-2 text-sm font-semibold text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/20" /><span className="mt-1 block text-[10px] normal-case text-muted">{row.unit}</span></label></div>)}<div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4"><span className="flex items-center gap-2 text-xs text-muted"><AlertTriangle className="h-4 w-4 text-warning-ink" /> Nilai sudah diubah? Tetap periksa sebelum ajukan.</span><Button onClick={() => onNotice("Saran bahan dikirim ke draft Permintaan Stok untuk ditinjau.")}><ArrowRight className="h-4 w-4" /> Kirim ke permintaan stok</Button></div></CardContent></Card></div></>;
}

function SupplierRanking({ onNotice }: { onNotice: (message: string) => void }) {
  const [weights, setWeights] = useState({ delivery: 35, quality: 30, price: 20, capacity: 15 });
  const totalWeight = Object.values(weights).reduce((sum, value) => sum + value, 0);
  const rankedSuppliers = SUPPLIERS.map((supplier) => ({ ...supplier, score: (supplier.delivery * weights.delivery + supplier.quality * weights.quality + supplier.price * weights.price + supplier.capacity * weights.capacity) / 100 })).sort((a, b) => b.score - a.score);
  return <><div className="grid gap-4 xl:grid-cols-[.72fr_1.28fr]"><Card><CardHeader><div><CardTitle>Bobot metode SAW</CardTitle><p className="mt-1 text-xs text-muted">Geser prioritas kriteria untuk menghitung ulang ranking.</p></div><Factory className="h-5 w-5 text-muted" /></CardHeader><CardContent className="space-y-4">{([["delivery", "Ketepatan kirim"], ["quality", "Kualitas barang"], ["price", "Harga kontrak"], ["capacity", "Kapasitas"]] as const).map(([key, label]) => <label key={key} className="block text-sm font-semibold text-ink">{label}<span className="mt-2 flex items-center gap-3"><input type="range" min="0" max="100" value={weights[key]} onChange={(event) => setWeights((current) => ({ ...current, [key]: Number(event.target.value) }))} className="h-2 flex-1 accent-brand" /><span className="w-10 text-right text-xs tabular text-muted">{weights[key]}%</span></span></label>)}<div className={`flex items-center justify-between rounded-control p-3 text-xs ${totalWeight === 100 ? "bg-success-soft text-success-ink" : "bg-warning-soft text-warning-ink"}`}><span>Total bobot</span><strong>{totalWeight}%</strong></div><Button className="w-full" disabled={totalWeight !== 100} onClick={() => onNotice("Bobot supplier tersimpan dan ranking diperbarui.")}><Save className="h-4 w-4" /> Simpan bobot</Button></CardContent></Card><Card><CardHeader><div><CardTitle>Ranking supplier</CardTitle><p className="mt-1 text-xs text-muted">Skor gabungan dari data pengiriman dan penerimaan MIS.</p></div><Badge variant="success">SAW aktif</Badge></CardHeader><CardContent className="space-y-3">{rankedSuppliers.map((supplier, index) => <div key={supplier.name} className="rounded-card border border-border p-4"><div className="flex flex-wrap items-center gap-3"><span className={`grid h-9 w-9 place-items-center rounded-full text-sm font-bold ${index === 0 ? "bg-warning-soft text-warning-ink" : "bg-surface-2 text-muted"}`}>#{index + 1}</span><div className="min-w-0 flex-1"><p className="font-semibold text-ink">{supplier.name}</p><p className="text-xs text-muted">Skor rekomendasi {supplier.score.toFixed(1)}</p></div><Badge variant={index === 0 ? "success" : "neutral"}>Pilihan {index === 0 ? "utama" : "alternatif"}</Badge></div><div className="mt-4 grid grid-cols-4 gap-2 text-center">{[["Kirim", supplier.delivery], ["Mutu", supplier.quality], ["Harga", supplier.price], ["Kapasitas", supplier.capacity]].map(([label, value]) => <div key={label} className="rounded-control bg-surface-2 p-2"><p className="text-[10px] uppercase tracking-wide text-muted-2">{label}</p><p className="mt-1 text-sm font-bold tabular text-ink">{value}</p></div>)}</div><p className="mt-3 text-xs leading-5 text-muted"><strong className="text-ink-2">Kenapa saran ini muncul:</strong> supplier memiliki skor gabungan tertinggi dengan bobot saat ini.</p></div>)}</CardContent></Card></div></>;
}

function WhatIfSimulation() {
  const [price, setPrice] = useState(18000);
  const [discount, setDiscount] = useState(0);
  const [volume, setVolume] = useState(1200);
  const netPrice = price * (1 - discount / 100);
  const revenue = netPrice * volume;
  const cost = 7200 * volume;
  const margin = revenue === 0 ? 0 : ((revenue - cost) / revenue) * 100;
  return <><div className="grid gap-5 xl:grid-cols-[.72fr_1.28fr]"><Card><CardHeader><div><CardTitle>Asumsi simulasi</CardTitle><p className="mt-1 text-xs text-muted">Ubah input untuk melihat estimasi dampak secara langsung.</p></div><Target className="h-5 w-5 text-muted" /></CardHeader><CardContent className="space-y-4"><label className="block text-sm font-semibold text-ink">Harga menu<input type="number" min="0" value={price} onChange={(event) => setPrice(Number(event.target.value))} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/20" /></label><label className="block text-sm font-semibold text-ink">Diskon<span className="mt-2 flex items-center gap-3"><input type="range" min="0" max="30" value={discount} onChange={(event) => setDiscount(Number(event.target.value))} className="h-2 flex-1 accent-brand" /><span className="w-12 text-right text-sm tabular text-ink">{discount}%</span></span></label><label className="block text-sm font-semibold text-ink">Estimasi volume penjualan<input type="number" min="0" value={volume} onChange={(event) => setVolume(Number(event.target.value))} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/20" /></label><div className="rounded-control bg-surface-2 p-3 text-xs leading-5 text-muted">Harga bersih menjadi <strong className="text-ink">Rp {Math.round(netPrice).toLocaleString("id-ID")}</strong> setelah diskon. Biaya bahan per porsi diasumsikan Rp 7.200.</div></CardContent></Card><Card><CardHeader><div><CardTitle>Estimasi dampak</CardTitle><p className="mt-1 text-xs text-muted">Bukan angka aktual; gunakan sebagai bahan diskusi keputusan.</p></div><Badge variant={margin >= 50 ? "success" : "warning"}>{margin >= 50 ? "Margin sehat" : "Perlu perhatian"}</Badge></CardHeader><CardContent><div className="grid gap-4 sm:grid-cols-3"><Metric icon={CircleDollarIcon} label="Pendapatan" value={`Rp ${(revenue / 1000000).toFixed(2).replace(".", ",")} jt`} hint={`${volume.toLocaleString("id-ID")} porsi`} variant="brand" /><Metric icon={PackageCheck} label="Biaya bahan" value={`Rp ${(cost / 1000000).toFixed(2).replace(".", ",")} jt`} hint="Estimasi pemakaian" variant="warning" /><Metric icon={TrendingUp} label="Margin" value={`${margin.toFixed(1).replace(".", ",")}%`} hint="Pendapatan - bahan" variant={margin >= 50 ? "success" : "warning"} /></div><div className="mt-6 rounded-card bg-surface-2 p-4"><p className="text-sm font-semibold text-ink">Interpretasi</p><p className="mt-2 text-sm leading-6 text-muted">Dengan harga dan volume ini, pendapatan diperkirakan <strong className="text-ink-2">Rp {(revenue / 1000000).toFixed(2).replace(".", ",")} jt</strong>. Diskon {discount}% mengurangi pendapatan kotor, tetapi dapat dipakai untuk menguji target volume yang lebih tinggi.</p></div></CardContent></Card></div></>;
}

function MenuAnalysis() {
  return <><Card><CardHeader><div><CardTitle>Kuadran popularitas × margin</CardTitle><p className="mt-1 text-xs text-muted">Popularitas berdasarkan porsi terjual; margin berdasarkan kontribusi per menu.</p></div><Badge variant="brand">30 hari terakhir</Badge></CardHeader><CardContent><div className="grid gap-4 lg:grid-cols-[1fr_220px]"><div className="h-[360px] min-w-0"><ResponsiveContainer width="100%" height="100%"><ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 0 }}><CartesianGrid stroke="var(--border)" /><XAxis type="number" dataKey="x" name="Popularitas" domain={[0, 100]} tick={{ fill: "var(--muted-2)", fontSize: 11 }} tickFormatter={(value) => `${value}%`} /><YAxis type="number" dataKey="y" name="Margin" domain={[0, 100]} tick={{ fill: "var(--muted-2)", fontSize: 11 }} tickFormatter={(value) => `${value}%`} /><ReferenceLine x={60} stroke="var(--border-strong)" /><ReferenceLine y={50} stroke="var(--border-strong)" /><Tooltip cursor={{ strokeDasharray: "3 3" }} formatter={(value, name) => [`${value}%`, name === "x" ? "Popularitas" : "Margin"]} /><Scatter name="Menu" data={MENU_QUADRANTS} fill="var(--chart-red)" /></ScatterChart></ResponsiveContainer></div><div className="space-y-3"><Quadrant label="Star" description="Populer, margin tinggi" color="bg-success-soft text-success-ink" /><Quadrant label="Volume" description="Populer, margin perlu dijaga" color="bg-brand-soft text-brand" /><Quadrant label="Potential" description="Margin tinggi, perlu didorong" color="bg-warning-soft text-warning-ink" /><Quadrant label="Review" description="Evaluasi resep atau harga" color="bg-danger-soft text-danger-ink" /></div></div></CardContent></Card><Card><CardHeader><CardTitle>Label menu</CardTitle></CardHeader><CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{MENU_QUADRANTS.map((menu) => <div key={menu.name} className="flex items-center justify-between rounded-control bg-surface-2 px-3 py-3"><span className="text-sm font-semibold text-ink">{menu.name}</span><Badge variant={menu.quadrant === "Star" ? "success" : menu.quadrant === "Review" ? "danger" : "warning"}>{menu.quadrant}</Badge></div>)}</CardContent></Card></>;
}

function ParameterPanel({ onNotice }: { onNotice: (message: string) => void }) {
  const [minConfidence, setMinConfidence] = useState(70);
  const [horizon, setHorizon] = useState(7);
  const [scope, setScope] = useState("Cabang aktif");
  return <><Card><CardHeader><div><CardTitle>Parameter DSS</CardTitle><p className="mt-1 text-xs text-muted">Parameter ini dipakai oleh perhitungan rekomendasi berikutnya.</p></div><Settings2 className="h-5 w-5 text-muted" /></CardHeader><CardContent className="grid gap-5 md:grid-cols-2"><label className="block text-sm font-semibold text-ink">Minimum confidence<span className="mt-2 flex items-center gap-3"><input type="range" min="50" max="100" value={minConfidence} onChange={(event) => setMinConfidence(Number(event.target.value))} className="h-2 flex-1 accent-brand" /><span className="w-12 text-right tabular text-muted">{minConfidence}%</span></span><span className="mt-1 block text-xs font-normal text-muted">Saran di bawah ambang ditandai untuk review tambahan.</span></label><label className="block text-sm font-semibold text-ink">Horizon forecast<span className="mt-1 flex items-center gap-2"><Input type="number" min="1" max="30" value={horizon} onChange={(event) => setHorizon(Number(event.target.value))} /><span className="text-xs font-normal text-muted">hari</span></span></label><label className="block text-sm font-semibold text-ink">Scope data<select value={scope} onChange={(event) => setScope(event.target.value)} className="mt-1 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>Cabang aktif</option><option>Area saya</option><option>Semua cabang</option></select></label><div className="rounded-control bg-surface-2 p-4 text-sm text-muted"><p className="font-semibold text-ink">Konfigurasi aktif</p><p className="mt-1 text-xs leading-5">Confidence {minConfidence}% · forecast {horizon} hari · scope {scope.toLowerCase()}.</p></div></CardContent><div className="flex justify-end border-t border-border px-5 py-4"><Button onClick={() => onNotice("Parameter DSS tersimpan dan akan dipakai pada perhitungan berikutnya.")}><Save className="h-4 w-4" /> Simpan parameter</Button></div></Card><Card><CardHeader><CardTitle>Prinsip penggunaan DSS</CardTitle></CardHeader><CardContent className="grid gap-3 md:grid-cols-3"><Principle icon={Users} title="Manusia memutuskan" text="Rekomendasi tidak mengubah transaksi secara otomatis." /><Principle icon={CircleHelp} title="Alasan terlihat" text="Setiap saran menyertakan faktor yang memengaruhi hasil." /><Principle icon={RefreshCwIcon} title="Data terukur" text="Model membaca kontrak data dan timestamp sumbernya." /></CardContent></Card></>;
}

function Metric({ label, value, hint, icon: Icon, variant }: { label: string; value: string; hint: string; icon: typeof PackageCheck; variant: "brand" | "success" | "warning" | "danger" | "neutral" }) {
  const iconClass = variant === "success" ? "bg-success-soft text-success-ink" : variant === "warning" ? "bg-warning-soft text-warning-ink" : variant === "danger" ? "bg-danger-soft text-danger-ink" : variant === "brand" ? "bg-brand-soft text-brand" : "bg-surface-2 text-muted";
  return <Card><CardContent className="flex min-w-0 items-start gap-2 p-3 sm:gap-2.5 sm:p-4"><span className={`grid h-8 w-8 shrink-0 place-items-center rounded-control ${iconClass}`}><Icon className="h-4 w-4" /></span><div className="min-w-0 flex-1"><p className="text-[11px] text-muted sm:text-xs">{label}</p><p className="mt-1 whitespace-nowrap font-display text-base font-bold tabular text-ink sm:text-lg">{value}</p><p className="mt-1 text-[11px] leading-4 text-muted-2 sm:text-xs sm:leading-5">{hint}</p></div></CardContent></Card>;
}

function Quadrant({ label, description, color }: { label: string; description: string; color: string }) {
  return <div className="flex items-start gap-2"><span className={`mt-0.5 h-3 w-3 shrink-0 rounded-full ${color.split(" ")[0]}`} /><div><p className={`text-sm font-semibold ${color.split(" ")[1]}`}>{label}</p><p className="text-xs leading-5 text-muted">{description}</p></div></div>;
}

function Principle({ icon: Icon, title, text }: { icon: typeof Users; title: string; text: string }) {
  return <div className="rounded-card border border-border p-4"><Icon className="h-5 w-5 text-brand" /><p className="mt-3 text-sm font-semibold text-ink">{title}</p><p className="mt-1 text-xs leading-5 text-muted">{text}</p></div>;
}

const CircleDollarIcon = CircleDollarSign;

const RefreshCwIcon = RefreshCw;
