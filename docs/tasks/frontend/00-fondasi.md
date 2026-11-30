# Frontend — Fondasi

Kerangka dua aplikasi sebelum fitur per sistem dikerjakan.

> Acuan UI web: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|
| FE-FND-01 | Scaffold web: React + TypeScript + Vite + Tailwind + shadcn/ui | P1 | — | `npm run dev` jalan; komponen shadcn dasar (Button, Card, Input, Dialog, Table) terpasang |
| FE-FND-02 | Shell layout web: sidebar, topbar, area konten, responsif | P1 | FE-FND-01 | Mengikuti layout di `design-system.md`; sidebar jadi rail ikon di tablet dan hilang di ponsel; tidak ada overflow horizontal |
| FE-FND-03 | Routing berbasis role + guard + halaman 403/404 | P1 | FE-FND-02 | Route hanya bisa dibuka role berizin; halaman terlarang dan tidak ditemukan tampil benar |
| FE-FND-04 | API client + auth interceptor + refresh token + pemetaan error | P1 | FE-FND-01 | Token disisipkan otomatis; 401 memicu refresh sekali lalu logout bila gagal |
| FE-FND-05 | Data fetching & cache (TanStack Query) + paginasi + toast | P1 | FE-FND-04 | Daftar memakai `page`/`per_page`; loading, error, dan sukses tampil konsisten |
| FE-FND-06 | Komponen bersama web: DataTable, Form, Dialog, Sheet, Tabs, Card, Badge, Chart | P1 | FE-FND-02 | Token dan spesifikasi komponen mengikuti `design-system.md`; dipakai ulang di minimal dua halaman; fokus keyboard terlihat |
| FE-FND-07 | Pemilih area/cabang + konteks cakupan | P1 | FE-FND-05 | Area Manager bisa berpindah cabang/area; pilihan tersimpan di state global |
| FE-FND-08 | Login staf, logout, profil, ganti password | P1 | FE-FND-04 | Login staf sukses masuk ke dashboard sesuai role; logout membersihkan sesi |
| FE-FND-09 | Indikator waktu sinkronisasi + tombol sinkron manual | P1 | FE-FND-05 | Waktu sinkron terakhir tampil di halaman laporan/dashboard; tombol memicu `POST /reports/sync` |
| FE-FND-10 | Scaffold mobile: Flutter + Riverpod + Dio + go_router | P1 | — | `flutter run` jalan; struktur `core/` dan `features/` terbentuk |
| FE-FND-11 | Mobile auth dua alur (staf/pelanggan) + secure storage + routing | P1 | FE-FND-10 | Login staf dan pelanggan terpisah; token tersimpan aman; routing mengikuti `actor_type` |
| FE-FND-12 | Komponen mobile bersama: grid menu, keranjang, badge status, pratinjau tiket | P1 | FE-FND-10 | Komponen dipakai di POS dan alur pelanggan; tahan layar kecil |
| FE-FND-13 | State loading, kosong, error, dan pesan koneksi di web + mobile | P1 | FE-FND-05, FE-FND-10 | Setiap layar punya empty state dan error state yang jelas; tidak ada layar putih |
| FE-FND-14 | Pass aksesibilitas + responsif (fokus, kontras, ukuran teks) | P2 | FE-FND-02, FE-FND-11 | Sesuai bagian aksesibilitas `design-system.md`; fokus keyboard terlihat; teks fungsional ≥ 11px; kontras AA |

## Catatan teknis

- **Web:** `features/` satu folder per modul backend; `lib/` berisi api client, auth, util; `routes/` berisi routing per role.
- **UI web:** token warna/tipe/spasi dan spesifikasi komponen diambil dari [design-system.md](design-system.md); mockup acuan [`../../mockup-dashboard.html`](../../mockup-dashboard.html). Jangan menulis hex baru di komponen.
- **Mobile:** `core/` berisi api client, auth, tema; `features/` berisi `auth`, `pos`, `orders`, `printing`, `menu_reco`, `announcements`, `shifts`.
- **Mock API:** siapkan adapter mock (MSW untuk web, interceptor Dio untuk mobile) agar fitur bisa didemokan sebelum backend selesai.
- **Format uang:** tampilkan sebagai rupiah tanpa desimal; data dari API berupa integer rupiah.
- **Format error API:** `{ "error": { "code", "message", "details" } }` dipetakan ke toast/form.

## Perintah Arsitektur Modular Monolith

- Struktur frontend wajib mengikuti batas modul backend: `web/src/features/<modul>/` dan `mobile/lib/features/<modul>/`; jangan menaruh logika domain baru di `AppShell`, `App`, atau halaman generik.
- Modul hanya berkomunikasi melalui API client, adapter, dan tipe kontrak publik; jangan mengimpor implementasi internal modul lain.
- Komponen visual lintas modul ditempatkan di `components/ui/` atau `features/_shared/`, sedangkan state, form, query, dan aturan domain tetap berada di modul pemiliknya.
- Route dan komponen UI wajib mengikuti permission serta scope dari token; mock adapter harus mempertahankan kontrak API yang sama dengan backend.
- Setiap task selesai harus mencantumkan modul yang disentuh dan memastikan tidak ada dependensi silang yang melanggar batas domain.
