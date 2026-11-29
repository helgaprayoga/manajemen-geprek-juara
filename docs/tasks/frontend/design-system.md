# Design System — Web (Geprek Juara)

**Status:** v1.0 · **Platform:** Web (React + TypeScript + Tailwind + shadcn/ui)
**Sumber kebenaran visual:** [`../../mockup-dashboard.html`](../../mockup-dashboard.html)

Dokumen ini menurunkan token dan aturan komponen dari mockup dashboard yang sudah dibuat. Semua halaman web manajemen/gudang wajib mengikuti token di sini; jangan menulis nilai hex baru di komponen.

---

## 1. Prinsip

1. **Putih bersih, premium SaaS/ERP.** Latar putih, kartu putih dengan garis tipis, bayangan sangat halus.
2. **Warna solid, tanpa gradient.** Tidak ada gradient dekoratif, glass/blur, atau teks bergradasi.
3. **Warna grafik default dipertahankan.** Merah tetap merah, hijau tetap hijau, amber tetap amber, biru tetap biru.
4. **Merah cabai hanya untuk brand dan aksi utama.** Status memakai semantik hijau/kuning/merah, bukan warna brand.
5. **Angka itu raja.** Nilai uang/metrik memakai `font-variant-numeric: tabular-nums` dan font display.
6. **Kontras dan fokus tidak dikompromikan.** Semua teks memenuhi WCAG AA; fokus keyboard selalu terlihat.
7. **Rapat untuk data, lapang untuk keputusan.** Tabel dan filter rapat; judul, KPI, dan kartu keputusan diberi ruang.

---

## 2. Arsitektur token (3 lapis)

```
Primitive (palet mentah)
   ↓
Semantic (peran: bg, surface, ink, brand, status)
   ↓
Component (dipakai langsung oleh komponen)
```

### 2.1 Primitive

| Kelompok | Nama | Nilai |
|---|---|---|
| Netral | `white` | `#ffffff` |
| Netral | `neutral-50` | `#fafafb` |
| Netral | `neutral-100` | `#f4f4f5` |
| Netral | `neutral-150` | `#f1f1f3` |
| Netral | `neutral-200` | `#ececee` |
| Netral | `neutral-250` | `#e3e3e6` |
| Netral | `neutral-300` | `#dcdce1` |
| Netral | `neutral-400` | `#cfcfd4` |
| Netral | `neutral-500` | `#6e6e76` |
| Netral | `neutral-600` | `#71717a` |
| Netral | `neutral-700` | `#3f3f46` |
| Netral | `neutral-900` | `#141417` |
| Brand | `brand-50` | `#fcebec` |
| Brand | `brand-500` | `#b3121d` |
| Brand | `brand-700` | `#8f0e17` |
| Grafik | `red-600` | `#dc2626` |
| Grafik | `green-600` | `#16a34a` |
| Grafik | `amber-500` | `#f59e0b` |
| Grafik | `blue-600` | `#2563eb` |
| Grafik | `purple-600` | `#7c3aed` |
| Status | `success-soft` | `#e7f6ec` |
| Status | `success-ink` | `#116b33` |
| Status | `warning-soft` | `#fef3e2` |
| Status | `warning-ink` | `#92400e` |
| Status | `danger-soft` | `#fdecec` |
| Status | `danger-ink` | `#b91c1c` |

### 2.2 Semantic (sama dengan `:root` di mockup)

| Token | Nilai | Fungsi |
|---|---|---|
| `--bg` | `#ffffff` | Latar halaman |
| `--surface` | `#ffffff` | Kartu, sidebar, kontrol |
| `--surface-2` | `#fafafb` | Isian halus, hover, track |
| `--border` | `#ececee` | Garis default |
| `--border-strong` | `#e3e3e6` | Garis kontrol (input, tombol) |
| `--ink` | `#141417` | Teks utama |
| `--ink-2` | `#3f3f46` | Teks sekunder |
| `--muted` | `#71717a` | Teks tersier |
| `--muted-2` | `#6e6e76` | Label mikro, meta |
| `--brand` | `#b3121d` | Aksi utama, nav aktif, tautan |
| `--brand-strong` | `#8f0e17` | Hover aksi utama |
| `--brand-soft` | `#fcebec` | Latar nav aktif, ring fokus |
| `--chart-red` | `#dc2626` | Seri grafik / status kritis |
| `--chart-green` | `#16a34a` | Seri grafik / status sehat |
| `--chart-amber` | `#f59e0b` | Seri grafik / status perhatian |
| `--chart-blue` | `#2563eb` | Seri grafik |
| `--chart-purple` | `#7c3aed` | Seri grafik |
| `--green-soft` / `--green-ink` | `#e7f6ec` / `#116b33` | Chip/pill positif |
| `--amber-soft` / `--amber-ink` | `#fef3e2` / `#92400e` | Chip/pill perhatian |
| `--red-soft` / `--red-ink` | `#fdecec` / `#b91c1c` | Chip/pill negatif |
| `--radius` | `14px` | Radius kartu |
| `--shadow` | `0 1px 2px rgba(16,16,20,.04)` | Bayangan kartu |
| `--font` | `"Manrope", "Segoe UI", system-ui, sans-serif` | Teks UI |
| `--font-display` | `"Sora", "Manrope", system-ui, sans-serif` | Judul, angka besar |

### 2.3 Component

| Token | Nilai | Dipakai oleh |
|---|---|---|
| `button-primary-bg` | `var(--brand)` | `.btn.primary` |
| `button-primary-bg-hover` | `var(--brand-strong)` | `.btn.primary:hover` |
| `button-default-bg` | `var(--surface)` | `.btn` |
| `button-default-bg-hover` | `var(--surface-2)` | `.btn:hover` |
| `focus-ring` | `2px solid var(--brand)` + `offset 2px` | semua elemen fokus |
| `nav-active-bg` | `var(--brand-soft)` | `.nav-item.active` |
| `nav-active-fg` | `var(--brand)` | `.nav-item.active` |
| `kpi-bg` | `var(--surface)` | `.kpi` |
| `kpi-shadow` | `var(--shadow)` | `.kpi` |
| `table-head-fg` | `var(--muted-2)` | `thead th` |
| `row-hover-bg` | `var(--surface-2)` | `tbody tr:hover` |

---

## 3. Tipografi

**Font:** `Manrope` untuk UI/teks; `Sora` untuk judul dan angka besar. Muat dari Google Fonts dengan fallback sistem.

| Token | Font | Size | Weight | Line-height | Tracking | Pemakaian |
|---|---|---|---|---|---|---|
| `display-xl` | Sora | 29px | 700 | 1.15 | −0.03em | Nilai KPI |
| `display-lg` | Sora | 25px | 700 | 1.2 | −0.03em | Judul halaman (`h1`) |
| `heading` | Sora | 15px | 700 | 1.2 | −0.01em | Judul kartu (`h2`) |
| `body` | Manrope | 14px | 400–500 | 1.5 | 0 | Teks isi |
| `body-strong` | Manrope | 13.5px | 500–600 | 1.35 | 0 | Item nav, sel tabel |
| `label` | Manrope | 12.5px | 600 | 1.3 | 0.01em | Label KPI, total |
| `meta` | Manrope | 12px | 500 | 1.4 | 0 | Subjudul, chip, catatan |
| `micro` | Manrope | 11px | 600 | 1.2 | 0.07–0.09em | Header tabel, label grup (uppercase) |

Aturan:
- Ukuran teks fungsional **minimum 11px**; teks isi **14px**.
- Uang dan metrik selalu `tabular-nums`.
- Judul memakai `text-wrap: balance` bila tersedia.
- Jangan memakai monospace untuk angka biasa (hanya kode/data teknis).

---

## 4. Spasi, radius, bayangan

### Spasi (skala 4px dengan pengecualian)

`2 · 3 · 4 · 5 · 6 · 7 · 8 · 9 · 10 · 11 · 12 · 14 · 15 · 16 · 18 · 20 · 21 · 22 · 24 · 28 · 32 · 40`

| Konteks | Nilai |
|---|---|
| Padding kartu | `20px 20px 18px` |
| Padding KPI | `18px 18px 16px` |
| Padding sidebar | `20px 16px 16px` |
| Padding topbar | `14px 32px` |
| Padding konten | `28px 32px 40px` |
| Jarak grid | `16px` |
| Jarak antar grup nav | `22px` |
| Jarak label → isi | `8–12px` |

### Radius

| Nilai | Pemakaian |
|---|---|
| `6px` | Tooltip, tombol segmen |
| `8px` | Wadah segmented control |
| `9px` | Tombol, input, nav item |
| `10px` | Kartu user mini |
| `11px` | Brand mark |
| `12px` | System bar |
| `14px` | Kartu, KPI |
| `999px` | Pill, chip, badge, track |

### Bayangan

| Token | Nilai | Pemakaian |
|---|---|---|
| `shadow-sm` | `0 1px 2px rgba(16,16,20,.04)` | Kartu, KPI |
| `shadow-hover` | `0 6px 20px rgba(16,16,20,.06)` | KPI saat hover (+ `translateY(-1px)`) |
| `shadow-seg` | `0 1px 2px rgba(16,16,20,.08)` | Tombol segmen aktif |

---

## 5. Layout & responsif

| Area | Ukuran |
|---|---|
| Sidebar | `264px` tetap, `position: sticky` |
| Rail ikon | `76px` (≤ 980px) |
| Sidebar | disembunyikan (≤ 760px) |
| Topbar | sticky, `padding: 14px 32px` |
| Konten | `max-width: 1320px`, `margin: 0 auto`, `padding: 28px 32px 40px` |
| KPI grid | 4 kolom → 2 (≤ 1180) → 1 (≤ 760) |
| Grid 2 kolom | `1.62fr 1fr` → 1 kolom (≤ 1180) |

Breakpoint: **1180px** (grid), **980px** (sidebar rail), **760px** (sidebar hilang, topbar wrap, kartu penuh).

---

## 6. Komponen

Setiap komponen di bawah sudah ada di `mockup-dashboard.html` dan harus dipetakan ke komponen shadcn/ui yang setara.

### 6.1 App shell

- **Sidebar:** brand mark `38×38` radius `11px` warna `--brand`; nama brand Sora 15px; label grup uppercase 11px `--muted-2`; item nav radius 9px, aktif `--brand-soft` + `--brand`.
- **Topbar:** pemilih konteks (area/cabang), pencarian, tombol ikon notifikasi (badge 7px), avatar + nama/role.
- **Konten:** judul halaman + aksi di kanan.

| Elemen | Default | Hover | Aktif |
|---|---|---|---|
| Nav item | teks `--ink-2`, ikon `--muted` | bg `--surface-2`, teks `--ink` | bg `--brand-soft`, teks/ikon `--brand`, weight 600 |
| Context select | border `--border-strong`, bg `--surface` | border `#cfcfd4`, bg `--surface-2` | — |
| Icon button | border `--border-strong` | bg `--surface-2` | — |

### 6.2 Button

| Properti | Default | Primary |
|---|---|---|
| Tinggi | `38px` | `38px` |
| Padding | `0 15px` | `0 15px` |
| Radius | `9px` | `9px` |
| Font | Manrope 13px/600 | Manrope 13px/600 |
| BG | `--surface` | `--brand` |
| Border | `1px --border-strong` | `1px --brand` |
| Teks | `--ink` | `#fff` |
| Hover BG | `--surface-2` | `--brand-strong` |

State: default, hover, fokus (`2px --brand` offset 2), disabled (opacity 50%, cursor not-allowed), loading (spinner + teks tetap).

### 6.3 KPI card

- Wadah: `--surface`, border `1px --border`, radius `14px`, shadow `--shadow`, padding `18px`.
- Label 12.5px/600 `--muted`; chip delta di kanan.
- Nilai: Sora 29px/700 `--ink`, tabular-nums.
- Subteks 12px `--muted`, angka penting `--ink-2`/600.
- Hover: border `--border-strong`, shadow `shadow-hover`, `translateY(-1px)`.

### 6.4 Chip delta

| Varian | BG | Teks | Isi |
|---|---|---|---|
| Naik / positif | `--green-soft` | `--green-ink` | `▲ 12,4%` |
| Turun / negatif | `--red-soft` | `--red-ink` | `▼ 1,4 pp` |
| Netral | `--surface-2` | `--muted` | `0,0%` |

Radius `999px`, padding `3px 8px`, font 12px/700, tabular-nums.

### 6.5 Card & card head

- Card: `--surface`, border `1px --border`, radius `14px`, shadow `--shadow`, padding `20px 20px 18px`, `min-width: 0`.
- Card head: judul Sora 15px/700; subjudul 12px `--muted`; aksi di kanan (`margin-left: auto`).
- Di ≤760px: card head wrap, aksi turun ke baris sendiri.

### 6.6 Segmented control

- Wadah: bg `--surface-2`, border `1px --border`, radius 8px, padding 3px.
- Tombol: 12px/600 `--muted`, radius 6px, padding `5px 10px`.
- Aktif: bg `#fff`, teks `--ink`, shadow `shadow-seg`.

### 6.7 Grafik batang

- Plot tinggi `216px` (≤760px: `180px`).
- Gridline: `1px #f1f1f3`, horizontal.
- Batang: warna `--chart-red` untuk satu seri, radius `6px 6px 2px 2px`, gap 10px.
- Tooltip: bg `#141417`, teks putih 11px/600, radius 6px, muncul saat hover.
- Label sumbu X: 11px `--muted-2`, rata tengah.
- Seri ganda memakai warna default: merah, hijau, amber, biru, ungu.

### 6.8 Daftar peringatan

- Item: padding `14px 6px`, garis bawah `1px #f4f4f5`.
- Titik severity 8px: merah (`--chart-red`), amber (`--chart-amber`), biru (`--chart-blue`).
- Judul 13px/600; deskripsi 12px `--muted`; waktu 11px `--muted-2`.
- Tautan aksi di bawah: 12.5px/600 `--brand`, underline saat hover.

### 6.9 Tabel data

- Font 13px; header 11px/600 uppercase tracking `.07em` `--muted-2`; border bawah `--border`.
- Sel: padding 12px; border bawah `#f4f4f5`; teks `--ink-2`.
- Angka: rata kanan, `--ink`, weight 600, tabular-nums.
- Hover baris: bg `--surface-2`.
- Sel cabang: nama 13px/600 `--ink`, sub 12px `--muted-2`.
- Bungkus dengan scroll horizontal (`overflow-x: auto`) di layar sempit.

### 6.10 Status pill

| Status | BG | Teks | Titik |
|---|---|---|---|
| Sehat | `--green-soft` | `--green-ink` | `--chart-green` |
| Perhatian | `--amber-soft` | `--amber-ink` | `--chart-amber` |
| Kritis | `--red-soft` | `--red-ink` | `--chart-red` |

Radius `999px`, padding `4px 9px`, font 12px/600, titik 6px.

### 6.11 Horizontal bar

- Baris: label 13px/600 `--ink`; nilai tabular-nums; persen 12px `--muted`.
- Track: tinggi 8px, bg `--surface-2`, border `1px #f2f2f4`, radius 999px.
- Fill: warna seri (`--chart-red/green/amber/blue`), radius 999px.
- Total di bawah: garis atas `--border`, label 12.5px `--muted`, nilai Sora 15px/700.

### 6.12 System bar

- Wadah: bg `--surface-2`, border `1px --border`, radius 12px, padding `14px 16px`.
- Pill sistem: bg `#fff`, border `1px --border-strong`, radius 999px, 12px/600, titik hijau 6px.
- Catatan waktu di kanan: 12px `--muted-2`.

### 6.13 Avatar

- `34×34`, radius 50%, bg `#141417`, teks putih 12px/700.
- Varian kecil untuk topbar; inisial 2 huruf.

### 6.14 State loading, kosong, error

| State | Tampilan |
|---|---|
| Loading | Skeleton blok dengan radius token; tanpa layout shift |
| Kosong | Ikon garis + judul 15px + penjelasan 13px `--muted` + aksi utama |
| Error | Pesan jelas + tombol `Coba lagi`; detail teknis disembunyikan |
| Tanpa akses | Halaman 403 dengan tautan kembali ke dashboard |

---

## 7. Aksesibilitas

| Pasangan | Rasio | Lolos |
|---|---|---|
| `--ink` di `#fff` | ±17:1 | AA/AAA |
| `--muted` di `#fff` | ±4,9:1 | AA |
| `--muted-2` di `#fff` | ±5,1:1 | AA |
| `--brand` di `#fff` | ±6,9:1 | AA |
| `#fff` di `--brand` | ±6,9:1 | AA |
| `--green-ink` di `--green-soft` | ±5,9:1 | AA |
| `--amber-ink` di `--amber-soft` | ±5,9:1 | AA |
| `--red-ink` di `--red-soft` | ±5,7:1 | AA |

- Fokus: `outline: 2px solid var(--brand); outline-offset: 2px`.
- Teks fungsional ≥ 11px; teks isi ≥ 14px.
- Jangan menyampaikan status hanya lewat warna; sertakan label teks (mis. "Kritis").
- Hormati `prefers-reduced-motion`.

---

## 8. Gerak

- Durasi transisi `120–200ms`, easing standar.
- Hover KPI: `translateY(-1px)` + bayangan halus.
- Jangan memakai animasi pulse pada titik status dekoratif.
- Tidak ada animasi masuk yang berulang di setiap bagian.

---

## 9. Konten & format

- Bahasa Indonesia, sapaan netral.
- Uang: `Rp 2,84 M`, `Rp 612 jt`, `Rp 150 rb`; nilai mentah integer rupiah.
- Tanggal: `1–28 November 2026`; waktu: `08.42 WIB`.
- Label aksi menyebut aksi: `Sinkronkan`, `Ekspor PDF`, `Lihat semua`, `Pesan paket ini`.
- Status pesanan: `Menunggu`, `Dikonfirmasi`, `Siap`, `Selesai`, `Dibatalkan`.
- Status kesehatan: `Sehat`, `Perhatian`, `Kritis`.

---

## 10. Pemetaan ke React + shadcn/ui

| Token / komponen | Implementasi |
|---|---|
| Warna & radius | CSS variables di `:root` + theme Tailwind (`bg-surface`, `text-ink`, `border-border`, `rounded-lg` = 14px) |
| Font | `--font` Manrope, `--font-display` Sora |
| Button | shadcn `Button` + varian `default`/`primary` |
| Card/KPI | shadcn `Card` + komponen `KpiCard` |
| Tabel | TanStack Table + shadcn `Table` |
| Form | React Hook Form + Zod + shadcn `Form`, `Input`, `Select` |
| Dialog/Sheet | shadcn `Dialog`, `Sheet` |
| Tabs/Segmented | shadcn `Tabs` atau komponen `Segmented` |
| Chart | Recharts; warna dari `var(--chart-*)` |
| Toast | shadcn `Toast`/Sonner |
| Sidebar | shadcn `Sidebar` |

Aturan implementasi:
- **Jangan** menulis hex langsung di komponen; pakai token.
- **Jangan** memakai gradient, glass, atau bayangan hard-offset.
- Grafik memakai warna default token, bukan monokrom brand.
- Semua angka uang/metrik memakai `tabular-nums`.

---

## 11. Do / Don't

**Do**
- Latar putih, kartu putih, garis `1px --border`, bayangan `--shadow`.
- Merah brand untuk aksi utama dan nav aktif saja.
- Hijau untuk positif, amber untuk perhatian, merah untuk kritis.
- Angka besar dengan Sora + tabular-nums.
- Ruang lega di sekitar judul dan kartu keputusan.

**Don't**
- Gradient, glass/blur dekoratif, atau teks bergradasi.
- Garis kiri berwarna >1px pada kartu/alert.
- Merah untuk metrik positif.
- Teks isi di bawah 14px atau teks fungsional di bawah 11px.
- Animasi pulse dekoratif pada titik status.
- Sparkline/progress ring sebagai pengganti konten.

---

## 12. Hubungan dengan PRD

- Layar acuan: **Dashboard Eksekutif (EIS, I1–I6)** di `mockup-dashboard.html`.
- Komponen dipakai ulang di: TPS web (tabel stok, form), MIS (laporan + grafik), OAS (inbox approval, notifikasi), KMS (daftar artikel), DSS (ranking, rekomendasi), ES (konsultasi + penjelasan).
- Task frontend yang mengikat dokumen ini: `FE-FND-02` (shell), `FE-FND-06` (komponen bersama), `FE-FND-14` (aksesibilitas), dan seluruh task UI sistem.
- Mobile Flutter memakai token warna dan tipografi yang sama, tetapi spesifikasi komponennya didokumentasikan terpisah.

---

## 13. Riwayat

| Versi | Tanggal | Perubahan |
|---|---|---|
| 1.0 | 29 November 2026 | Token, tipografi, layout, komponen, dan aturan aksesibilitas diturunkan dari `mockup-dashboard.html` |
