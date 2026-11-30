import {
  BookOpen,
  Check,
  ChevronLeft,
  ChevronRight,
  ClipboardCheck,
  Clock3,
  Edit3,
  FileText,
  Filter,
  List,
  Plus,
  Search,
  Tag,
  Trophy,
  Utensils,
} from "lucide-react";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/lib/auth";

type ArticleType = "SOP" | "Resep" | "FAQ";
type ArticleStatus = "Terbit" | "Draf";
type Article = {
  id: string;
  title: string;
  type: ArticleType;
  summary: string;
  body: string;
  tags: string[];
  version: number;
  status: ArticleStatus;
  updated: string;
  author: string;
  history: { version: number; date: string; author: string; note: string }[];
};

const INITIAL_ARTICLES: Article[] = [
  {
    id: "KMS-001",
    title: "SOP membuka kasir pagi",
    type: "SOP",
    summary: "Langkah wajib sebelum menerima pesanan pertama di cabang.",
    body: "1. Nyalakan printer thermal dan pastikan kertas cukup.\n2. Login dengan akun kasir cabang.\n3. Periksa ketersediaan menu dan bahan kritis.\n4. Hitung modal kas awal dan catat di buku kas.\n5. Pastikan area kasir bersih sebelum jam buka.",
    tags: ["kasir", "opening", "harian"],
    version: 3,
    status: "Terbit",
    updated: "30 Nov 2026",
    author: "Admin Pusat",
    history: [
      { version: 3, date: "30 Nov 2026", author: "Admin Pusat", note: "Menambahkan pemeriksaan bahan kritis." },
      { version: 2, date: "12 Nov 2026", author: "Admin Pusat", note: "Memperjelas langkah rekonsiliasi modal." },
      { version: 1, date: "2 Nov 2026", author: "Owner Demo", note: "Versi awal diterbitkan." },
    ],
  },
  {
    id: "KMS-014",
    title: "Ayam geprek original",
    type: "Resep",
    summary: "Standar porsi, takaran bumbu, dan penyajian untuk satu porsi.",
    body: "Porsi: 1 piring\n\nBahan utama:\n- Ayam fillet 120 g\n- Tepung crispy 45 g\n- Sambal bawang 35 g\n- Nasi putih 180 g\n\nPenyajian: letakkan nasi, ayam, dan sambal secara terpisah. Gunakan foto referensi plating cabang sebagai acuan.",
    tags: ["ayam", "menu", "standar porsi"],
    version: 5,
    status: "Terbit",
    updated: "28 Nov 2026",
    author: "Admin Pusat",
    history: [{ version: 5, date: "28 Nov 2026", author: "Admin Pusat", note: "Menyesuaikan takaran sambal bawang." }, { version: 4, date: "15 Nov 2026", author: "Admin Pusat", note: "Pembaruan foto referensi." }],
  },
  {
    id: "KMS-021",
    title: "Kapan void atau refund diajukan?",
    type: "FAQ",
    summary: "Ketentuan pembatalan transaksi dan approval Store Manager.",
    body: "Void diajukan bila transaksi sudah tercatat tetapi pesanan dibatalkan, misalnya salah input atau pelanggan membatalkan sebelum pesanan disajikan. Void dan refund memerlukan approval Store Manager. Selalu cantumkan alasan yang jelas pada form pengajuan.",
    tags: ["kasir", "transaksi", "approval"],
    version: 2,
    status: "Terbit",
    updated: "25 Nov 2026",
    author: "Admin Pusat",
    history: [{ version: 2, date: "25 Nov 2026", author: "Admin Pusat", note: "Menambahkan contoh kasus refund." }, { version: 1, date: "10 Nov 2026", author: "Owner Demo", note: "Versi awal diterbitkan." }],
  },
  {
    id: "KMS-024",
    title: "SOP menutup kasir",
    type: "SOP",
    summary: "Rekonsiliasi kas dan penutupan shift secara tertib.",
    body: "1. Selesaikan pesanan yang masih berjalan.\n2. Cetak rekap transaksi hari ini.\n3. Hitung uang tunai dan bandingkan dengan sistem.\n4. Ajukan void bila ada selisih.\n5. Absen pulang dan serahkan kunci kasir.",
    tags: ["kasir", "closing", "shift"],
    version: 1,
    status: "Terbit",
    updated: "22 Nov 2026",
    author: "Admin Pusat",
    history: [{ version: 1, date: "22 Nov 2026", author: "Admin Pusat", note: "Versi awal diterbitkan." }],
  },
  {
    id: "KMS-031",
    title: "Sambal bawang standar cabang",
    type: "Resep",
    summary: "Takaran sambal bawang untuk satu porsi dan batch kecil.",
    body: "Satu porsi: cabai rawit 12 g, bawang putih 8 g, minyak panas 15 ml, garam 1 g. Ulek kasar dan sajikan maksimal 30 menit setelah dibuat.",
    tags: ["sambal", "resep", "standar porsi"],
    version: 1,
    status: "Draf",
    updated: "21 Nov 2026",
    author: "Admin Pusat",
    history: [{ version: 1, date: "21 Nov 2026", author: "Admin Pusat", note: "Draf untuk review Store Manager." }],
  },
];

const TRAINING = [
  { title: "Orientasi kasir baru", category: "Kasir", lessons: 5, completed: 4, score: "88%" },
  { title: "Keamanan pangan dasar", category: "Operasional", lessons: 4, completed: 2, score: "Belum ada" },
  { title: "Standar penyajian menu", category: "Dapur", lessons: 6, completed: 6, score: "96%" },
];

function typeVariant(type: ArticleType) {
  return type === "SOP" ? "brand" : type === "Resep" ? "success" : "warning";
}

function typeIcon(type: ArticleType) {
  return type === "SOP" ? FileText : type === "Resep" ? Utensils : ClipboardCheck;
}

export function KnowledgePage() {
  const { user } = useAuth();
  const canManage = user?.roles.some((role) => role === "owner" || role === "admin_pusat") ?? false;
  const [view, setView] = useState<"library" | "training">("library");
  const [articles, setArticles] = useState(INITIAL_ARTICLES);
  const [query, setQuery] = useState("");
  const [typeFilter, setTypeFilter] = useState<ArticleType | "all">("all");
  const [tagFilter, setTagFilter] = useState("all");
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<Article | null>(null);
  const [editorOpen, setEditorOpen] = useState(false);
  const [editing, setEditing] = useState<Article | null>(null);
  const [trainingOpen, setTrainingOpen] = useState(false);
  const [quizAnswer, setQuizAnswer] = useState<string | null>(null);
  const [quizComplete, setQuizComplete] = useState(false);
  const [form, setForm] = useState({ title: "", type: "SOP" as ArticleType, summary: "", body: "", tags: "", status: "Draf" as ArticleStatus });
  const pageSize = 4;
  const readableArticles = canManage ? articles : articles.filter((article) => article.status === "Terbit");
  const tags = [...new Set(readableArticles.flatMap((article) => article.tags))];
  const filtered = readableArticles.filter((article) => {
    const haystack = `${article.title} ${article.summary} ${article.body} ${article.tags.join(" ")}`.toLowerCase();
    return (typeFilter === "all" || article.type === typeFilter) && (tagFilter === "all" || article.tags.includes(tagFilter)) && haystack.includes(query.toLowerCase());
  });
  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize));
  const visible = filtered.slice((page - 1) * pageSize, page * pageSize);

  function updateFilter<T>(setter: (value: T) => void, value: T) {
    setter(value);
    setPage(1);
  }

  function openEditor(article?: Article) {
    setEditing(article ?? null);
    setForm(article ? { title: article.title, type: article.type, summary: article.summary, body: article.body, tags: article.tags.join(", "), status: article.status } : { title: "", type: "SOP", summary: "", body: "", tags: "", status: "Draf" });
    setEditorOpen(true);
  }

  function saveArticle() {
    if (!form.title.trim() || !form.body.trim()) return;
    const tags = form.tags.split(",").map((tag) => tag.trim().toLowerCase()).filter(Boolean);
    if (editing) {
      setArticles((current) => current.map((article) => article.id === editing.id ? { ...article, title: form.title, type: form.type, summary: form.summary, body: form.body, tags, status: form.status, version: article.version + 1, updated: "Baru saja", history: [{ version: article.version + 1, date: "Baru saja", author: user?.full_name ?? "Admin Pusat", note: "Perubahan artikel disimpan." }, ...article.history] } : article));
    } else {
      const next: Article = { id: `KMS-${String(articles.length + 32).padStart(3, "0")}`, title: form.title, type: form.type, summary: form.summary, body: form.body, tags, status: form.status, version: 1, updated: "Baru saja", author: user?.full_name ?? "Admin Pusat", history: [{ version: 1, date: "Baru saja", author: user?.full_name ?? "Admin Pusat", note: "Artikel dibuat." }] };
      setArticles((current) => [next, ...current]);
    }
    setEditorOpen(false);
  }

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div><p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">KMS · Knowledge Management</p><h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink">Knowledge base</h1><p className="mt-2 max-w-2xl text-sm text-muted">SOP, resep, FAQ, dan pelatihan yang menjadi rujukan kerja setiap cabang.</p></div>
        {canManage && <Button onClick={() => openEditor()}><Plus className="h-4 w-4" /> Buat artikel</Button>}
      </header>

      <div className="flex flex-wrap gap-2 border-b border-border pb-3" role="tablist" aria-label="Konten knowledge">
        <Button role="tab" aria-selected={view === "library"} variant={view === "library" ? "primary" : "secondary"} onClick={() => setView("library")}><BookOpen className="h-4 w-4" /> Pustaka artikel</Button>
        <Button role="tab" aria-selected={view === "training"} variant={view === "training" ? "primary" : "secondary"} onClick={() => setView("training")}><Trophy className="h-4 w-4" /> Pelatihan & kuis</Button>
      </div>

      {view === "library" ? <>
        <div className="grid gap-4 sm:grid-cols-3"><Card><CardContent className="flex items-center gap-3 p-5"><span className="grid h-10 w-10 place-items-center rounded-control bg-brand-soft text-brand"><BookOpen className="h-5 w-5" /></span><div><p className="text-xs text-muted">Artikel aktif</p><p className="font-display text-xl font-bold tabular-nums text-ink">{articles.filter((article) => article.status === "Terbit").length}</p></div></CardContent></Card><Card><CardContent className="flex items-center gap-3 p-5"><span className="grid h-10 w-10 place-items-center rounded-control bg-success-soft text-success-ink"><Utensils className="h-5 w-5" /></span><div><p className="text-xs text-muted">Resep & porsi</p><p className="font-display text-xl font-bold tabular-nums text-ink">{articles.filter((article) => article.type === "Resep").length}</p></div></CardContent></Card><Card><CardContent className="flex items-center gap-3 p-5"><span className="grid h-10 w-10 place-items-center rounded-control bg-warning-soft text-warning-ink"><Trophy className="h-5 w-5" /></span><div><p className="text-xs text-muted">Modul pelatihan</p><p className="font-display text-xl font-bold tabular-nums text-ink">{TRAINING.length}</p></div></CardContent></Card></div>
        <Card><CardContent className="flex flex-wrap items-center gap-3 p-4"><div className="relative min-w-[230px] flex-1"><Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" /><Input value={query} onChange={(event) => updateFilter(setQuery, event.target.value)} placeholder="Cari judul, isi, atau tag..." className="pl-9" /></div><label className="flex items-center gap-2 text-xs font-semibold text-muted"><Filter className="h-4 w-4" /><select value={typeFilter} onChange={(event) => updateFilter(setTypeFilter, event.target.value as ArticleType | "all")} className="h-10 rounded-control border border-border-strong bg-surface px-3 text-sm font-medium text-ink"><option value="all">Semua jenis</option><option value="SOP">SOP</option><option value="Resep">Resep</option><option value="FAQ">FAQ</option></select></label><label className="flex items-center gap-2 text-xs font-semibold text-muted"><Tag className="h-4 w-4" /><select value={tagFilter} onChange={(event) => updateFilter(setTagFilter, event.target.value)} className="h-10 rounded-control border border-border-strong bg-surface px-3 text-sm font-medium text-ink"><option value="all">Semua tag</option>{tags.map((tag) => <option key={tag}>{tag}</option>)}</select></label></CardContent></Card>
        <div className="grid gap-4 lg:grid-cols-2">{visible.map((article) => { const Icon = typeIcon(article.type); return <button key={article.id} type="button" onClick={() => setSelected(article)} className="text-left"><Card className="h-full transition-shadow hover:border-border-strong hover:shadow-hover"><CardContent className="flex h-full gap-4 p-5"><span className="grid h-11 w-11 shrink-0 place-items-center rounded-control bg-surface-2 text-brand"><Icon className="h-5 w-5" /></span><span className="min-w-0 flex-1"><span className="flex flex-wrap items-center gap-2"><span className="font-semibold text-ink">{article.title}</span><Badge variant={typeVariant(article.type)}>{article.type}</Badge><Badge variant={article.status === "Terbit" ? "success" : "neutral"}>{article.status}</Badge></span><span className="mt-2 block text-sm leading-6 text-muted">{article.summary}</span><span className="mt-3 flex flex-wrap items-center gap-2 text-xs text-muted-2"><span>{article.id}</span><span>·</span><span>v{article.version}</span><span>·</span><span>{article.updated}</span></span><span className="mt-3 flex flex-wrap gap-1.5">{article.tags.map((tag) => <span key={tag} className="rounded-pill bg-surface-2 px-2 py-1 text-[11px] font-semibold text-muted">#{tag}</span>)}</span></span><ChevronRight className="mt-1 h-4 w-4 shrink-0 text-muted-2" /></CardContent></Card></button>; })}</div>
        {visible.length === 0 && <Card><CardContent className="flex min-h-48 flex-col items-center justify-center gap-2 text-center"><Search className="h-8 w-8 text-muted-2" /><p className="font-semibold text-ink">Artikel tidak ditemukan</p><p className="text-sm text-muted">Coba ubah kata kunci, jenis, atau tag.</p></CardContent></Card>}
        <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-muted"><span>Menampilkan {visible.length} dari {filtered.length} artikel yang tersedia.</span><div className="flex items-center gap-2"><Button size="icon" variant="secondary" aria-label="Halaman sebelumnya" disabled={page === 1} onClick={() => setPage((current) => current - 1)}><ChevronLeft className="h-4 w-4" /></Button><span className="min-w-20 text-center text-xs font-semibold text-ink">Halaman {page} / {pageCount}</span><Button size="icon" variant="secondary" aria-label="Halaman berikutnya" disabled={page >= pageCount} onClick={() => setPage((current) => current + 1)}><ChevronRight className="h-4 w-4" /></Button></div></div>
      </> : <div className="grid gap-4 lg:grid-cols-3">{TRAINING.map((module) => { const progress = Math.round((module.completed / module.lessons) * 100); return <Card key={module.title}><CardHeader><div className="flex items-start justify-between gap-3"><div><Badge variant="brand">{module.category}</Badge><CardTitle className="mt-3">{module.title}</CardTitle></div><Trophy className="h-5 w-5 text-chart-amber" /></div></CardHeader><CardContent><div className="flex items-center justify-between text-xs text-muted"><span>{module.completed} dari {module.lessons} materi</span><span className="font-semibold text-ink">{progress}%</span></div><div className="mt-2 h-2 overflow-hidden rounded-pill bg-surface-2"><div className="h-full rounded-pill bg-chart-green" style={{ width: `${progress}%` }} /></div><div className="mt-4 flex items-center justify-between"><span className="text-xs text-muted">Skor terakhir: <strong className="text-ink">{module.score}</strong></span><Button size="sm" onClick={() => { setTrainingOpen(true); setQuizComplete(false); setQuizAnswer(null); }}>{progress === 100 ? "Ulangi kuis" : "Lanjut belajar"}</Button></div></CardContent></Card>; })}</div>}

      <Dialog open={Boolean(selected)} onOpenChange={(open) => !open && setSelected(null)} title={selected?.title ?? "Detail artikel"}>{selected && <div className="space-y-5"><div className="flex flex-wrap items-center gap-2"><Badge variant={typeVariant(selected.type)}>{selected.type}</Badge><Badge variant={selected.status === "Terbit" ? "success" : "neutral"}>{selected.status}</Badge><span className="text-xs text-muted-2">{selected.id} · versi {selected.version} · {selected.updated}</span></div><p className="whitespace-pre-wrap text-sm leading-7 text-ink-2">{selected.body}</p><div className="flex flex-wrap gap-1.5">{selected.tags.map((tag) => <span key={tag} className="rounded-pill bg-surface-2 px-2 py-1 text-xs font-semibold text-muted">#{tag}</span>)}</div><div className="rounded-card border border-border p-4"><div className="flex items-center gap-2"><Clock3 className="h-4 w-4 text-brand" /><p className="text-sm font-semibold text-ink">Riwayat perubahan</p></div><div className="mt-3 space-y-3">{selected.history.map((version) => <div key={`${version.version}-${version.date}`} className="flex gap-3"><span className="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full bg-chart-green" /><div><p className="text-sm font-semibold text-ink">Versi {version.version} · {version.date}</p><p className="text-xs text-muted">{version.author} · {version.note}</p></div></div>)}</div></div>{canManage && <div className="flex justify-end"><Button onClick={() => { setSelected(null); openEditor(selected); }}><Edit3 className="h-4 w-4" /> Edit & terbitkan versi baru</Button></div>}</div>}</Dialog>

      <Dialog open={editorOpen} onOpenChange={setEditorOpen} title={editing ? `Edit artikel · v${editing.version + 1}` : "Buat artikel KMS"}><div className="space-y-4"><div className="grid gap-4 sm:grid-cols-2"><label className="block text-sm font-semibold text-ink">Judul<Input value={form.title} onChange={(event) => setForm((current) => ({ ...current, title: event.target.value }))} placeholder="Contoh: SOP membuka kasir pagi" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Jenis<select value={form.type} onChange={(event) => setForm((current) => ({ ...current, type: event.target.value as ArticleType }))} className="mt-2 h-10 w-full rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>SOP</option><option>Resep</option><option>FAQ</option></select></label></div><label className="block text-sm font-semibold text-ink">Ringkasan<Input value={form.summary} onChange={(event) => setForm((current) => ({ ...current, summary: event.target.value }))} placeholder="Ringkasan singkat artikel" className="mt-2" /></label><label className="block text-sm font-semibold text-ink">Isi artikel<div className="mt-2 flex items-center gap-1 rounded-t-control border border-b-0 border-border-strong bg-surface-2 p-2"><span className="inline-flex h-7 items-center gap-1 rounded-control px-2 text-xs font-semibold text-muted"><List className="h-3.5 w-3.5" /> Teks kaya sederhana</span><span className="text-xs text-muted-2">Gunakan baris baru untuk langkah dan daftar.</span></div><textarea value={form.body} onChange={(event) => setForm((current) => ({ ...current, body: event.target.value }))} placeholder="Tulis SOP, resep, atau jawaban FAQ..." className="min-h-40 w-full rounded-b-control border border-border-strong bg-surface px-3 py-2 text-sm font-normal leading-6 text-ink outline-none placeholder:text-muted-2 focus:border-brand focus:ring-2 focus:ring-brand/20" /></label><label className="block text-sm font-semibold text-ink">Tag<span className="mt-1 block text-xs font-normal text-muted">Pisahkan dengan koma, misalnya kasir, opening, harian.</span><Input value={form.tags} onChange={(event) => setForm((current) => ({ ...current, tags: event.target.value }))} placeholder="kasir, operasional" className="mt-2" /></label><label className="flex items-center gap-3 text-sm font-semibold text-ink"><select value={form.status} onChange={(event) => setForm((current) => ({ ...current, status: event.target.value as ArticleStatus }))} className="h-10 rounded-control border border-border-strong bg-surface px-3 text-sm font-normal text-ink"><option>Draf</option><option>Terbit</option></select><span className="font-normal text-muted">Simpan sebagai draf atau langsung terbitkan versi ini.</span></label><div className="flex justify-end gap-2"><Button variant="secondary" onClick={() => setEditorOpen(false)}>Batal</Button><Button disabled={!form.title.trim() || !form.body.trim()} onClick={saveArticle}><Check className="h-4 w-4" /> Simpan versi</Button></div></div></Dialog>

      <Dialog open={trainingOpen} onOpenChange={setTrainingOpen} title="Kuis · Orientasi kasir baru"><div className="space-y-5"><div className="flex items-center justify-between"><Badge variant="brand">Materi 5 dari 5</Badge><span className="text-xs font-semibold text-muted">Progres 80%</span></div><div><p className="font-semibold text-ink">Apa langkah pertama sebelum menerima pesanan pertama?</p><div className="mt-3 space-y-2">{["Menghitung omzet hari sebelumnya", "Memastikan printer dan kertas siap", "Mengubah harga menu", "Menutup shift sebelumnya"].map((answer) => <button key={answer} type="button" onClick={() => setQuizAnswer(answer)} className={`flex w-full items-center gap-3 rounded-control border p-3 text-left text-sm transition-colors ${quizAnswer === answer ? "border-brand bg-brand-soft text-brand" : "border-border-strong text-ink-2 hover:bg-surface-2"}`}><span className="grid h-5 w-5 shrink-0 place-items-center rounded-full border border-current text-xs">{quizAnswer === answer ? <Check className="h-3 w-3" /> : ""}</span>{answer}</button>)}</div></div>{quizComplete && <div className="rounded-control bg-success-soft p-3 text-sm text-success-ink">Jawaban benar. Skor modul Anda diperbarui menjadi 100%.</div>}<div className="flex justify-end gap-2"><Button variant="secondary" onClick={() => setTrainingOpen(false)}>Nanti</Button><Button disabled={!quizAnswer} onClick={() => setQuizComplete(true)}>{quizComplete ? "Selesai" : "Periksa jawaban"}</Button></div></div></Dialog>
    </div>
  );
}
