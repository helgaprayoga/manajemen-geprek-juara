import {
  AlertTriangle,
  Beaker,
  Check,
  CircleHelp,
  ClipboardCheck,
  Edit3,
  Gauge,
  Lightbulb,
  Plus,
  Save,
  Settings2,
  ShieldCheck,
  Thermometer,
  ToggleLeft,
  Wrench,
} from "lucide-react";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/lib/auth";

type Consultation = "stock" | "quality" | "sales" | "equipment" | "rules";
type Severity = "Kritis" | "Perhatian" | "Aman";

const CONSULTATIONS: { value: Consultation; label: string; icon: typeof AlertTriangle }[] = [
  { value: "stock", label: "Stok kritis", icon: AlertTriangle },
  { value: "quality", label: "Kualitas bahan", icon: Beaker },
  { value: "sales", label: "Penjualan turun", icon: Gauge },
  { value: "equipment", label: "Peralatan dapur", icon: Wrench },
  { value: "rules", label: "Editor aturan", icon: Settings2 },
];

const RULES = [
  { id: "ES-R-001", name: "Stok di bawah minimum", when: "stok_saat_ini < stok_minimum", then: "Percepat permintaan replenishment", priority: 1, active: true },
  { id: "ES-R-002", name: "Bahan hampir kedaluwarsa", when: "sisa_hari_kedaluwarsa <= 7", then: "Terapkan FIFO dan prioritaskan pemakaian", priority: 2, active: true },
  { id: "ES-R-003", name: "Kualitas bahan segar buruk", when: "bau != normal OR warna != normal", then: "Tolak atau retur bahan", priority: 1, active: true },
  { id: "ES-R-004", name: "Penjualan turun beruntun", when: "penjualan_7_hari < target * 0.8", then: "Periksa ketersediaan menu dan jalankan promo", priority: 3, active: false },
];

function severityVariant(value: Severity) {
  return value === "Kritis" ? "danger" : value === "Perhatian" ? "warning" : "success";
}

export function ExpertPage() {
  const { user } = useAuth();
  const canManage = user?.roles.some((role) => role === "owner" || role === "admin_pusat") ?? false;
  const [mode, setMode] = useState<Consultation>("stock");
  const [result, setResult] = useState<Consultation | null>("stock");
  const [notice, setNotice] = useState<string | null>(null);

  return <div className="space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">ES · Expert System</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Konsultasi operasional</h1><p className="mt-2 max-w-2xl text-sm text-muted">Mesin aturan IF–THEN membantu diagnosis. Setiap saran menyertakan fakta dan aturan yang memicunya.</p></div><Badge variant="brand"><ShieldCheck className="h-3.5 w-3.5" /> Explainable rules</Badge></header>
    {notice && <div className="flex items-center justify-between rounded-control border border-success-ink/20 bg-success-soft px-4 py-3 text-sm text-success-ink"><span className="flex items-center gap-2"><Check className="h-4 w-4" /> {notice}</span><button type="button" onClick={() => setNotice(null)} className="font-semibold hover:underline">Tutup</button></div>}
    <div className="flex flex-wrap gap-2 border-b border-border pb-3" role="tablist" aria-label="Mode Expert System">{CONSULTATIONS.filter((item) => item.value !== "rules" || canManage).map((item) => { const Icon = item.icon; return <Button key={item.value} role="tab" aria-selected={mode === item.value} size="sm" variant={mode === item.value ? "primary" : "secondary"} onClick={() => { setMode(item.value); setResult(null); }}><Icon className="h-4 w-4" /> {item.label}</Button>; })}</div>
    {mode === "stock" && <StockConsultation onRun={() => setResult("stock")} />}
    {mode === "quality" && <QualityConsultation onRun={() => setResult("quality")} />}
    {mode === "sales" && <SalesConsultation onRun={() => setResult("sales")} />}
    {mode === "equipment" && <EquipmentConsultation onRun={() => setResult("equipment")} />}
    {mode === "rules" && canManage && <RuleEditor onNotice={setNotice} />}
    {result && mode !== "rules" && <DiagnosisResult type={result} />}
  </div>;
}

function StockConsultation({ onRun }: { onRun: () => void }) {
  const [item, setItem] = useState("Ayam fillet");
  const [issue, setIssue] = useState("minimum");
  const [branch, setBranch] = useState("Cabang Kemang");
  return <ConsultationLayout icon={AlertTriangle} title="Konsultasi stok" description="Identifikasi bahan kritis atau mendekati kedaluwarsa dari fakta snapshot operasional." onRun={onRun} action="Jalankan diagnosis"><div className="grid gap-4 sm:grid-cols-2"><label className="block text-sm font-semibold text-ink">Cabang<select value={branch} onChange={(event) => setBranch(event.target.value)} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>Cabang Kemang</option><option>Cabang Tebet</option><option>Cabang Dago</option></select></label><label className="block text-sm font-semibold text-ink">Bahan<select value={item} onChange={(event) => setItem(event.target.value)} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>Ayam fillet</option><option>Cabai rawit</option><option>Beras premium</option><option>Minyak goreng</option></select></label></div><label className="block text-sm font-semibold text-ink">Fokus pemeriksaan<select value={issue} onChange={(event) => setIssue(event.target.value)} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option value="minimum">Di bawah stok minimum</option><option value="expiry">Mendekati kedaluwarsa</option><option value="both">Keduanya</option></select></label><div className="rounded-control bg-surface-2 p-3 text-xs leading-5 text-muted"><CircleHelp className="mr-1 inline h-3.5 w-3.5 text-brand" /> Fakta dibaca saat konsultasi dari snapshot stok cabang, bukan disimpan sebagai salinan di Expert System.</div></ConsultationLayout>;
}

function QualityConsultation({ onRun }: { onRun: () => void }) {
  const [smell, setSmell] = useState("normal");
  const [color, setColor] = useState("normal");
  const [texture, setTexture] = useState("normal");
  const [temperature, setTemperature] = useState("4");
  return <ConsultationLayout icon={Beaker} title="Pemeriksaan kualitas bahan segar" description="Isi ciri fisik saat Goods Receipt untuk mendapatkan keputusan terima, tolak, atau retur." onRun={onRun} action="Evaluasi kualitas"><div className="grid gap-4 sm:grid-cols-2"><FieldSelect label="Bau" value={smell} setValue={setSmell} options={[["normal", "Normal"], ["asam", "Asam/menyengat"]]} /><FieldSelect label="Warna" value={color} setValue={setColor} options={[["normal", "Normal"], ["berubah", "Berubah/gelap"]]} /><FieldSelect label="Tekstur" value={texture} setValue={setTexture} options={[["normal", "Normal"], ["lembek", "Lembek/lendir"]]} /><label className="block text-sm font-semibold text-ink">Suhu bahan (°C)<Input type="number" value={temperature} onChange={(event) => setTemperature(event.target.value)} className="mt-2" /></label></div><div className="rounded-control bg-surface-2 p-3 text-xs leading-5 text-muted"><Thermometer className="mr-1 inline h-3.5 w-3.5 text-brand" /> Aturan contoh: suhu dingin 0–5°C dan ciri fisik normal menghasilkan keputusan terima.</div></ConsultationLayout>;
}

function SalesConsultation({ onRun }: { onRun: () => void }) {
  return <ConsultationLayout icon={Gauge} title="Diagnosa penjualan turun" description="Temukan kemungkinan penyebab berdasarkan penjualan, ketersediaan menu, dan perubahan transaksi." onRun={onRun} action="Diagnosa penjualan"><div className="grid gap-4 sm:grid-cols-2"><label className="block text-sm font-semibold text-ink">Cabang<select className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>Cabang Kemang</option><option>Cabang Tebet</option><option>Cabang Dago</option></select></label><label className="block text-sm font-semibold text-ink">Periode<select className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>7 hari terakhir</option><option>14 hari terakhir</option><option>30 hari terakhir</option></select></label></div><label className="flex items-center gap-3 rounded-control border border-border p-3 text-sm text-ink"><input type="checkbox" defaultChecked className="h-4 w-4 accent-brand" /> Sertakan pemeriksaan menu tidak tersedia</label></ConsultationLayout>;
}

function EquipmentConsultation({ onRun }: { onRun: () => void }) {
  const [symptom, setSymptom] = useState("tidak_panas");
  return <ConsultationLayout icon={Wrench} title="Troubleshooting peralatan dapur" description="Jawab gejala utama untuk mendapatkan dugaan penyebab dan langkah awal yang aman." onRun={onRun} action="Mulai troubleshooting"><label className="block text-sm font-semibold text-ink">Peralatan<select className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>Deep fryer</option><option>Rice cooker</option><option>Freezer</option><option>Printer thermal</option></select></label><label className="block text-sm font-semibold text-ink">Gejala<select value={symptom} onChange={(event) => setSymptom(event.target.value)} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option value="tidak_panas">Tidak panas</option><option value="mati_total">Mati total</option><option value="bunyi">Bunyi tidak normal</option><option value="bocor">Bocor</option></select></label><div className="rounded-control bg-warning-soft p-3 text-xs leading-5 text-warning-ink"><AlertTriangle className="mr-1 inline h-3.5 w-3.5" /> Jangan membongkar peralatan bertegangan. Ikuti langkah awal dan eskalasi ke teknisi bila gejala berlanjut.</div></ConsultationLayout>;
}

function ConsultationLayout({ icon: Icon, title, description, children, onRun, action }: { icon: typeof AlertTriangle; title: string; description: string; children: React.ReactNode; onRun: () => void; action: string }) {
  return <Card><CardHeader><div><CardTitle className="flex items-center gap-2"><Icon className="h-5 w-5 text-brand" /> {title}</CardTitle><p className="mt-1 text-sm text-muted">{description}</p></div><Badge variant="neutral">IF–THEN</Badge></CardHeader><CardContent className="space-y-4">{children}<div className="flex justify-end border-t border-border pt-4"><Button onClick={onRun}><Lightbulb className="h-4 w-4" /> {action}</Button></div></CardContent></Card>;
}

function FieldSelect({ label, value, setValue, options }: { label: string; value: string; setValue: (value: string) => void; options: string[][] }) {
  return <label className="block text-sm font-semibold text-ink">{label}<select value={value} onChange={(event) => setValue(event.target.value)} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink">{options.map(([key, text]) => <option key={key} value={key}>{text}</option>)}</select></label>;
}

function DiagnosisResult({ type }: { type: Consultation }) {
  const data = type === "stock" ? { title: "Percepat replenishment dan terapkan FIFO", severity: "Kritis" as Severity, confidence: "94%", facts: ["Ayam fillet: 42 kg tersedia dari minimum 80 kg", "Permintaan rata-rata 9,7 kg/hari", "Lead time supplier aktif: 2 hari"], rule: "IF stok_saat_ini < stok_minimum THEN percepat_replenishment", reason: "Stok berada 47,5% di bawah batas minimum dan kebutuhan dua hari ke depan berisiko tidak tertutup.", actions: ["Buat permintaan stok minimal 80 kg", "Prioritaskan batch paling lama dengan FIFO", "Tinjau ulang setelah penerimaan supplier"] } : type === "quality" ? { title: "Terima bahan", severity: "Aman" as Severity, confidence: "91%", facts: ["Bau: normal", "Warna: normal", "Tekstur: normal", "Suhu: 4°C"], rule: "IF suhu BETWEEN 0 AND 5 AND ciri_fisik = normal THEN terima", reason: "Seluruh ciri fisik sesuai parameter penerimaan bahan segar dan suhu berada dalam rentang aman.", actions: ["Terima pada Goods Receipt", "Simpan di chiller sesuai label batch", "Catat pemeriksaan kualitas"] } : type === "sales" ? { title: "Periksa ketersediaan menu dan jalankan promo terbatas", severity: "Perhatian" as Severity, confidence: "78%", facts: ["Penjualan 7 hari turun 18% dari target", "Ayam Geprek Keju tidak tersedia 2 hari", "Transaksi turun paling besar pada jam 18.00–20.00"], rule: "IF penjualan_7_hari < target * 0.8 AND menu_tidak_tersedia = true THEN cek_availability + promo", reason: "Penurunan beriringan dengan menu utama yang tidak tersedia, sehingga pemulihan ketersediaan menjadi tindakan pertama.", actions: ["Pulihkan ketersediaan Ayam Geprek Keju", "Uji promo jam 18.00–20.00 selama 3 hari", "Pantau conversion rate setelah perubahan"] } : { title: "Periksa elemen pemanas dan sambungan listrik", severity: "Perhatian" as Severity, confidence: "82%", facts: ["Deep fryer: tidak panas", "Lampu indikator: menyala", "Kabel luar: tidak rusak"], rule: "IF indikator = menyala AND suhu tidak naik THEN periksa elemen pemanas", reason: "Indikator menerima daya, tetapi suhu tidak naik. Dugaan awal mengarah ke elemen pemanas atau thermostat.", actions: ["Matikan dan cabut sumber listrik", "Tunggu hingga dingin sebelum inspeksi visual", "Eskalasi ke teknisi jika elemen tidak normal"] };
  return <Card className="border-brand/20"><CardHeader><div><p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-2">Hasil konsultasi</p><CardTitle className="mt-1 flex items-center gap-2"><span className={`h-2.5 w-2.5 rounded-full ${data.severity === "Kritis" ? "bg-chart-red" : data.severity === "Aman" ? "bg-chart-green" : "bg-chart-amber"}`} /> {data.title}</CardTitle></div><Badge variant={severityVariant(data.severity)}>{data.severity} · {data.confidence}</Badge></CardHeader><CardContent className="grid gap-5 lg:grid-cols-[1fr_1fr]"><div className="space-y-4"><div><p className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted-2">Fakta yang dipakai</p><ul className="space-y-2">{data.facts.map((fact) => <li key={fact} className="flex gap-2 text-sm text-ink-2"><Check className="mt-0.5 h-4 w-4 shrink-0 text-success-ink" /> {fact}</li>)}</ul></div><div className="rounded-control bg-brand-soft p-4"><p className="text-xs font-semibold uppercase tracking-wide text-brand">Aturan terpicu</p><p className="mt-2 font-mono text-xs leading-5 text-ink-2">{data.rule}</p></div><p className="text-sm leading-6 text-muted"><strong className="text-ink-2">Kenapa saran ini muncul:</strong> {data.reason}</p></div><div className="rounded-card border border-border p-4"><p className="flex items-center gap-2 text-sm font-semibold text-ink"><ClipboardCheck className="h-4 w-4 text-brand" /> Rekomendasi tindakan</p><ol className="mt-3 space-y-3">{data.actions.map((action, index) => <li key={action} className="flex gap-3 text-sm text-ink-2"><span className="grid h-5 w-5 shrink-0 place-items-center rounded-full bg-surface-2 text-xs font-bold text-muted">{index + 1}</span>{action}</li>)}</ol></div></CardContent></Card>;
}

function RuleEditor({ onNotice }: { onNotice: (message: string) => void }) {
  const [rules, setRules] = useState(RULES);
  const [formOpen, setFormOpen] = useState(false);
  function toggle(id: string) { setRules((current) => current.map((rule) => rule.id === id ? { ...rule, active: !rule.active } : rule)); }
  return <><Card><CardHeader><div><CardTitle>Editor aturan & fakta</CardTitle><p className="mt-1 text-sm text-muted">Kelola rule IF–THEN, prioritas, dan status aktif mesin inferensi.</p></div><Button onClick={() => setFormOpen(true)}><Plus className="h-4 w-4" /> Buat aturan</Button></CardHeader><CardContent className="space-y-3">{rules.map((rule) => <div key={rule.id} className="flex flex-wrap items-center gap-4 rounded-card border border-border p-4"><span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-brand-soft text-brand"><Settings2 className="h-4 w-4" /></span><div className="min-w-0 flex-1"><div className="flex flex-wrap items-center gap-2"><p className="font-semibold text-ink">{rule.name}</p><Badge variant={rule.active ? "success" : "neutral"}>{rule.active ? "Aktif" : "Nonaktif"}</Badge></div><p className="mt-1 font-mono text-xs text-muted">IF {rule.when} THEN {rule.then}</p><p className="mt-1 text-xs text-muted-2">{rule.id} · Prioritas {rule.priority}</p></div><div className="flex gap-2"><Button size="sm" variant="secondary" onClick={() => toggle(rule.id)}><ToggleLeft className="h-3.5 w-3.5" /> {rule.active ? "Nonaktifkan" : "Aktifkan"}</Button><Button size="icon" variant="ghost" aria-label={`Edit ${rule.name}`}><Edit3 className="h-4 w-4" /></Button></div></div>)}</CardContent></Card><Dialog open={formOpen} onOpenChange={setFormOpen} title="Buat aturan IF–THEN"><div className="space-y-4"><label className="block text-sm font-semibold text-ink">Nama aturan<Input placeholder="Contoh: Stok di bawah minimum" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Kondisi IF<textarea placeholder="stok_saat_ini < stok_minimum" className="mt-2 min-h-20 w-full rounded-control border border-border-strong p-3 text-sm font-normal outline-none focus:border-brand focus:ring-2 focus:ring-brand/20" /></label><label className="block text-sm font-semibold text-ink">Kesimpulan THEN<Input placeholder="Percepat permintaan replenishment" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Prioritas<Input type="number" defaultValue="2" className="mt-2" /></label><div className="flex justify-end gap-2"><Button variant="secondary" onClick={() => setFormOpen(false)}>Batal</Button><Button onClick={() => { setFormOpen(false); onNotice("Aturan baru disimpan sebagai aktif setelah validasi."); }}><Save className="h-4 w-4" /> Simpan aturan</Button></div></div></Dialog></>;
}
