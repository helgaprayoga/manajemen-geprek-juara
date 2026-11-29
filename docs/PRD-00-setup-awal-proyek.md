# PRD: Setup Awal Proyek Geprek Juara (Fase 0 — Fondasi)

| | |
|---|---|
| **Nama kerja** | Setup Awal Proyek Geprek Juara |
| **Versi** | 1.0 (Draft) |
| **Tanggal** | 29 November 2026 |
| **Konteks** | Tugas mata kuliah Manajemen Sistem Informasi |
| **Posisi** | **PRD pertama yang wajib diimplementasikan** sebelum PRD/task fitur mana pun |
| **PRD induk** | [`PRD-sistem-informasi-ayam-geprek.md`](PRD-sistem-informasi-ayam-geprek.md), terutama bagian 8, 9, 11, dan 12 |

---

## 1. Ringkasan

PRD ini mendefinisikan **Fase 0 (Fondasi)**: menyiapkan seluruh kerangka proyek Geprek Juara agar tiga aplikasi (backend Flask, web React, mobile Flutter) dan tujuh database MySQL bisa berjalan, terhubung, dan bisa didemokan sebelum fitur bisnis ditulis.

Hasil akhir fase ini:

1. MySQL/MariaDB XAMPP menyediakan **tujuh database**; `python wsgi.py` membuat database/tabel yang belum ada dan menjalankan backend Flask.
2. Backend modular monolith punya **multi-bind**, inisialisasi tabel SQLAlchemy, format error seragam, OpenAPI, autentikasi staf/pelanggan, RBAC + cakupan, serta event/outbox idempotent.
3. Web React dan mobile Flutter bisa dijalankan, login memakai akun demo, dan menampilkan shell sesuai role.
4. Data demo awal (role, akun, area, cabang, gudang) diisi otomatis saat `python wsgi.py`.
5. Kualitas dijaga oleh lint, typecheck, test, dan CI; onboarding terdokumentasi.

Fase ini **tidak** mengerjakan fitur bisnis seperti POS, approval, laporan, atau rekomendasi. Fitur tersebut masuk PRD/task berikutnya.

## 2. Tujuan

1. Menyediakan repositori monorepo yang rapi dan mudah dijalankan ulang di mesin lain.
2. Menyediakan infrastruktur database terpisah per sistem sesuai PRD induk bagian 9.
3. Menyediakan kerangka backend yang siap diisi modul tanpa mengubah fondasi.
4. Menyediakan autentikasi dan otorisasi dasar agar semua role bisa login dan melihat menu yang benar.
5. Menyediakan mekanisme event lintas database yang aman (outbox + idempotensi).
6. Menyediakan kerangka web dan mobile yang mengikuti design system dan siap diisi layar fitur.
7. Menyediakan data demo awal otomatis saat backend start.
8. Menyediakan gerbang kualitas (lint, typecheck, test, CI) dan dokumentasi onboarding.

## 3. Non-tujuan

- Fitur bisnis TPS/OAS/KMS/MIS/DSS/ES/EIS (POS, stok, approval, laporan, rekomendasi, konsultasi, KPI).
- Penyempurnaan UI di luar shell, halaman login, dan state dasar.
- Deployment produksi, HTTPS, domain, dan penskalaan.
- Payment gateway, push notification, mode offline, KDS, pengiriman.
- Multi-bahasa (antarmuka Indonesia saja).
- Optimasi performa tingkat produksi; target fase ini adalah data demo berjalan cepat.

## 4. Ruang lingkup

| Termasuk | Tidak termasuk |
|---|---|
| Struktur repo, tooling, versi, `.env.example` | Fitur dan layar bisnis |
| XAMPP MySQL/MariaDB lokal, 7 database | Backup/restore produksi |
| Skeleton backend, config, health check | Endpoint bisnis lengkap |
| Multi-bind, inisialisasi tabel fondasi SQLAlchemy | Seluruh skema data final |
| Auth staf/pelanggan, JWT, RBAC, cakupan | Alur approval dan audit lengkap |
| Event bus, outbox, `processed_events`, sweeper | Seluruh event bisnis |
| OpenAPI, error seragam, pagination | Kontrak seluruh endpoint |
| Seed awal otomatis saat backend start + sinkronisasi stub | Data demo 60–90 hari penuh |
| Scaffold web + shell + login + mock API | Halaman per sistem |
| Scaffold mobile + auth + routing + tema | POS, pesanan, cetak tiket |
| Lint, typecheck, test, CI, dokumentasi | Uji beban dan uji keamanan menyeluruh |

## 5. Pemangku kepentingan

| Peran | Kepentingan |
|---|---|
| Mahasiswa/developer (implementer) | Acuan kerja yang jelas dan bisa dijalankan |
| Dosen/reviewer | Bukti fondasi benar sebelum fitur |
| Demonstran | Aplikasi bisa dinyalakan dan login semua role |
| Tim fitur berikutnya | Fondasi stabil: auth, DB, event, komponen, tema |

## 6. Asumsi dan ketergantungan

- Pengembangan di mesin lokal memakai XAMPP MySQL/MariaDB.
- Port default: MySQL `3306`, Flask `5000`, Vite `5173`.
- Versi acuan: Python 3.12, Node 20 LTS, Flutter 3.x stable, MySQL 8.
- Tidak ada layanan cloud atau kredensial pihak ketiga.
- Design system web mengikuti [`tasks/frontend/design-system.md`](tasks/frontend/design-system.md) dan mockup [`mockup-dashboard.html`](mockup-dashboard.html).
- PRD induk menjadi sumber kebenaran arsitektur, aturan database, dan konvensi API.

## 7. Arsitektur target

```
Flutter (Kasir, Pelanggan)        React + shadcn/ui (Manajemen)
             \                         /
              REST API JSON + JWT (/api/v1)
                        |
             Flask modular monolith
     identity | organization | sales | ...
                        |
        MySQL 8 — satu server, tujuh database
   geprek_tps  geprek_oas  geprek_kms  geprek_mis
   geprek_dss  geprek_es   geprek_eis
```

Struktur repositori target (mengacu PRD induk 8.4, ditambah berkas operasional):

```
geprekjuara/
├── backend/
│   ├── app/
│   │   ├── __init__.py        # create_app, registrasi modul
│   │   ├── core/              # config, db, security, events, outbox, errors, pagination
│   │   └── modules/           # identity, organization, ... (kerangka)
│   ├── wsgi.py                # create database/tabel, seed, dan jalankan API
│   ├── seeds/                 # data demo per database
│   ├── tests/
│   ├── requirements.txt       # atau pyproject.toml
│   └── Dockerfile
├── web/
│   ├── src/
│   │   ├── components/ui/     # shadcn
│   │   ├── features/
│   │   ├── lib/               # api client, auth, util
│   │   └── routes/
│   ├── package.json
│   └── Dockerfile (opsional)
├── mobile/
│   ├── lib/
│   │   ├── core/              # api client, auth, tema
│   │   └── features/
│   └── pubspec.yaml
├── docker/
│   └── mysql-init/            # 01-databases.sql, 02-users.sql, 03-grants.sql
├── docs/                      # PRD, task breakdown, mockup
│   ├── PRD-sistem-informasi-ayam-geprek.md
│   ├── PRD-00-setup-awal-proyek.md
│   ├── mockup-dashboard.html
│   └── tasks/
├── scripts/                   # make/ps1 helpers
├── .github/workflows/ci.yml
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .editorconfig
└── README.md
```

## 8. Kebutuhan fungsional

Prioritas: **P1** wajib, **P2** sebaiknya. Semua P1 harus selesai agar Fase 0 dinyatakan selesai.

### 8.1 Repositori dan tooling

| ID | Kebutuhan | Prio | Kriteria selesai |
|---|---|---|---|
| F0-01 | Struktur monorepo `backend/`, `web/`, `mobile/`, `docker/`, `docs/` (termasuk `docs/tasks/`), `scripts/` | P1 | Struktur ada; README menjelaskan peran tiap folder |
| F0-02 | Tooling dan versi terkunci (Python 3.12, Node 20, Flutter 3.x, MySQL 8) | P1 | Versi tertulis di README; `.nvmrc`/`.python-version`/`pubspec` konsisten |
| F0-03 | Berkas dasar repo: `.gitignore`, `.editorconfig`, `.env.example`, `README.md` | P1 | Tidak ada rahasia ter-commit; `.env` diabaikan; contoh env lengkap |
| F0-04 | Entry point sederhana: `python wsgi.py` untuk backend | P1 | Membuat database/tabel awal, seed demo, lalu menjalankan API |

### 8.2 Infrastruktur database

| ID | Kebutuhan | Prio | Kriteria selesai |
|---|---|---|---|
| F0-05 | XAMPP MySQL/MariaDB lokal aktif untuk backend development | P1 | Backend bisa tersambung ke host dan port XAMPP |
| F0-06 | Startup membuat tujuh database jika belum ada: `geprek_tps`, `_oas`, `_kms`, `_mis`, `_dss`, `_es`, `_eis` | P1 | `SHOW DATABASES` menampilkan ketujuhnya; charset `utf8mb4` |
| F0-07 | Kredensial database development dikonfigurasi lewat environment | P1 | Backend tersambung ke tujuh bind dengan konfigurasi lokal XAMPP |
| F0-08 | Zona waktu dan konvensi kolom (`created_at`, `updated_at`) konsisten | P2 | Waktu default `Asia/Jakarta`; kolom waktu ada di tabel fondasi |

### 8.3 Backend

| ID | Kebutuhan | Prio | Kriteria selesai |
|---|---|---|---|
| F0-09 | App factory `create_app(config)` + config dev/test/prod dari env | P1 | `python wsgi.py` jalan; config terbaca; tidak ada nilai rahasia hardcoded |
| F0-10 | `SQLALCHEMY_BINDS` tujuh bind + Base model `__bind_key__` | P1 | Smoke test menulis/membaca satu baris di tiap database |
| F0-11 | Inisialisasi awal tabel multi-database dengan SQLAlchemy `create_all()` | P1 | `python wsgi.py` membuat tabel yang belum ada pada bind yang benar; startup idempoten |
| F0-12 | Tabel fondasi: OAS (users, roles, permissions, role_permissions, user_roles, user_assignments, audit_logs) dan TPS (areas, branches, warehouses) | P1 | Tabel terbentuk; tidak ada FK lintas database |
| F0-13 | `outbox_events` + `processed_events` di setiap database | P1 | Tabel ada di tujuh database; `processed_events` punya unique `event_id` |
| F0-14 | Core HTTP: error seragam, pagination, CORS, request id, 404/405/422 | P1 | Error `{error:{code,message,details}}`; CORS hanya origin web; request id di log |
| F0-15 | Health check `GET /api/v1/health` | P1 | Mengembalikan status app + status tujuh database + versi + waktu |
| F0-16 | OpenAPI (flask-smorest) di `/api/v1/openapi.json` + Swagger UI | P1 | Dokumen valid; endpoint auth/health terdokumentasi; field `snake_case` |
| F0-17 | Auth staf: login, refresh, logout; password argon2/bcrypt | P1 | Login sukses mengembalikan access + refresh; password salah 401 |
| F0-18 | Auth pelanggan: register, login, refresh | P1 | Pelanggan bisa daftar dan login; token berisi `actor_type=customer` |
| F0-19 | RBAC + cakupan: `@require(permission)` dan `visible_branch_ids(user)` | P1 | Role tanpa izin 403; Area Manager hanya melihat area; Store Manager hanya cabang |
| F0-20 | Event bus in-process + dispatcher outbox + sweeper tiap menit | P1 | Event uji TPS→OAS terkirim; event gagal diulang; tidak hilang setelah restart |
| F0-21 | Idempotensi handler lewat `processed_events` | P1 | Event yang dikirim dua kali diproses satu kali |
| F0-22 | Seed demo idempoten saat startup dan `flask sync all` (stub) | P1 | Restart tidak menggandakan data; perintah sinkronisasi tersedia |
| F0-23 | Seed awal: role + permission, satu akun per role, 2 area, 3 cabang, 1 gudang | P1 | Akun demo bisa login; data wilayah sesuai PRD bagian 11 |
| F0-24 | Audit log dasar lewat event setelah transaksi sumber | P2 | Aksi uji tercatat di OAS tanpa memblokir transaksi sumber |
| F0-25 | Log terstruktur + level via env | P2 | Setiap request mencatat method, path, status, durasi, request id |

### 8.4 Web

| ID | Kebutuhan | Prio | Kriteria selesai |
|---|---|---|---|
| F0-26 | Scaffold Vite + React + TypeScript + Tailwind + shadcn/ui | P1 | `npm run dev` jalan; komponen dasar terpasang |
| F0-27 | Token design system (warna, font, radius, shadow) dari `design-system.md` | P1 | Token terpasang; tidak ada hex baru di komponen |
| F0-28 | Shell layout: sidebar, topbar, konten, responsif (rail ≤980px, hilang ≤760px) | P1 | Tidak ada overflow; tampil benar di desktop/tablet/ponsel |
| F0-29 | Routing berbasis role + guard + 403/404 | P1 | Route hanya terbuka untuk role berizin; halaman 403/404 benar |
| F0-30 | API client + interceptor token + refresh + pemetaan error | P1 | 401 memicu refresh sekali lalu logout bila gagal; error tampil konsisten |
| F0-31 | TanStack Query + state auth/UI + toast | P1 | Loading, error, sukses konsisten; cache daftar dasar berfungsi |
| F0-32 | Halaman login staf + logout + profil dasar | P1 | Login semua role masuk ke shell yang sesuai |
| F0-33 | Mock API (MSW) dengan fixture auth/health/menu | P2 | Web bisa didemokan tanpa backend; bisa dialihkan ke API asli lewat env |

### 8.5 Mobile

| ID | Kebutuhan | Prio | Kriteria selesai |
|---|---|---|---|
| F0-34 | Scaffold Flutter + Riverpod + Dio + go_router + secure storage | P1 | `flutter run` jalan; struktur `core/` dan `features/` terbentuk |
| F0-35 | Tema mobile memakai token warna/tipografi design system | P1 | Warna dan font konsisten dengan web |
| F0-36 | Auth dua alur (staf/pelanggan) + routing berdasarkan `actor_type` | P1 | Login staf dan pelanggan terpisah; route guard bekerja |
| F0-37 | Penyimpanan token aman + auto refresh + logout | P1 | Token bertahan setelah restart; refresh gagal memaksa logout |
| F0-38 | Konfigurasi API per platform (`10.0.2.2` emulator Android, localhost iOS) | P1 | Emulator/perangkat bisa mencapai backend; terdokumentasi |
| F0-39 | State loading, kosong, error, dan pesan koneksi | P1 | Tidak ada layar putih; pesan koneksi jelas |
| F0-40 | Mock interceptor Dio untuk demo tanpa backend | P2 | Login dan layar awal bisa didemokan tanpa backend |

### 8.6 Kualitas dan dokumentasi

| ID | Kebutuhan | Prio | Kriteria selesai |
|---|---|---|---|
| F0-41 | Backend: `ruff check`, `ruff format --check`, `pytest` | P1 | Semua lulus; test auth, multi-bind, outbox idempotent ada |
| F0-42 | Web: ESLint, Prettier, `tsc --noEmit`, `npm run build` | P1 | Semua lulus tanpa error |
| F0-43 | Mobile: `flutter analyze`, `flutter test` | P1 | Lulus; minimal satu widget test |
| F0-44 | CI (GitHub Actions) menjalankan lint/typecheck/test backend, web, mobile | P1 | CI hijau pada push/PR |
| F0-45 | README onboarding: prasyarat, quickstart, akun demo, port, troubleshooting | P1 | Developer baru bisa jalan ≤15 menit mengikuti README |
| F0-46 | Dokumentasi arsitektur dan keputusan (ADR singkat) | P2 | Alasan multi-db, outbox, monorepo tercatat |

## 9. Kebutuhan non-fungsional

| Aspek | Target |
|---|---|
| Keamanan | Rahasia lewat env; `.env` tidak ter-commit; password ter-hash; CORS terbatas; rate limit login (P2) |
| Reproduksibilitas | Lockfile backend/web/mobile; versi tertulis; `python wsgi.py` menyiapkan database/tabel secara idempoten |
| Keterjalanan | Dari clone ke login ≤15 menit (setelah image tersedia); health check siap |
| Keandalan | Event tidak hilang; duplikat tidak diproses ganda; inisialisasi skema dapat dijalankan ulang |
| Keterpeliharaan | Batas modul/database ditaati; tidak ada FK/JOIN lintas database |
| Portabilitas | Windows, macOS, Linux; emulator Android dan iOS terdokumentasi |
| Observabilitas | Log terstruktur, request id, health check per database |
| Kualitas | Test inti (auth, bind, outbox) wajib; lint/typecheck bersih |

## 10. Kriteria penerimaan Fase 0

Fase 0 dinyatakan selesai bila seluruh skenario berikut lulus:

1. **Clone bersih:** `git clone` → start XAMPP MySQL → set env koneksi → `python wsgi.py`.
2. **Database:** `SHOW DATABASES` menampilkan tujuh database dan health check semuanya `ok`.
3. **Inisialisasi skema:** `python wsgi.py` membuat tabel fondasi pada bind yang benar; start ulang tidak menggandakan tabel atau seed.
4. **Health:** `GET /api/v1/health` mengembalikan `status: ok` dan tujuh database `ok`.
5. **Login staf:** setiap akun demo bisa login dan menerima access + refresh token.
6. **Login pelanggan:** akun pelanggan bisa daftar/login; token `actor_type=customer`.
7. **RBAC + cakupan:** role tanpa izin mendapat 403; Area Manager/Store Manager hanya melihat data cakupannya.
8. **Event:** event uji TPS→OAS terkirim; pengiriman ganda diproses satu kali; event gagal diulang sweeper.
9. **Web:** login staf membuka shell; sidebar sesuai role; responsif di desktop/tablet/ponsel; token design system terpakai.
10. **Mobile:** login Kasir dan Pelanggan berhasil; token tersimpan aman; route sesuai `actor_type`.
11. **Seed:** data demo diisi otomatis dan idempoten saat startup; akun demo terdokumentasi.
12. **Kualitas:** test dan lint backend/web/mobile lulus; CI hijau.
13. **Dokumentasi:** README onboarding lengkap; tidak ada rahasia di repo.

## 11. Rencana kerja dan milestone

| Milestone | Isi | Requirement | Exit criteria |
|---|---|---|---|
| M0.1 Repo & tooling | Struktur, versi, env, perintah bantu | F0-01–F0-04 | Clone + README jalan |
| M0.2 Infrastruktur DB | XAMPP, tujuh database, konfigurasi koneksi | F0-05–F0-08 | `SHOW DATABASES` + koneksi bind benar |
| M0.3 Backend core | App factory, bind, `create_all`, core HTTP, health, OpenAPI | F0-09–F0-16 | Startup + health + Swagger lulus |
| M0.4 Identity & event | Auth staf/pelanggan, RBAC, cakupan, outbox, seed, CLI, log | F0-17–F0-25 | Login semua role + event uji idempotent |
| M0.5 Web | Scaffold, token, shell, routing, auth, mock | F0-26–F0-33 | Login web + shell responsif |
| M0.6 Mobile | Scaffold, tema, auth, routing, mock | F0-34–F0-40 | Login kasir/pelanggan + token aman |
| M0.7 Kualitas & docs | Lint, test, CI, onboarding, ADR | F0-41–F0-46 | Lint/test + CI hijau |

## 12. Risiko dan mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Skrip init MySQL tidak idempotent | Database/user dobel atau gagal | Gunakan `CREATE DATABASE IF NOT EXISTS`, `CREATE USER IF NOT EXISTS`, grant eksplisit |
| Migrasi multi-database rumit | Tabel masuk database salah | Satu folder per bind, `__bind_key__` eksplisit, test upgrade/downgrade |
| Emulator Android tidak mencapai backend | Mobile tidak bisa login | Dokumentasikan `10.0.2.2`, `--dart-define=API_BASE_URL`, cek firewall |
| CORS/JWT salah konfigurasi | Web gagal login | Env-driven, test 401/403, origin eksplisit |
| Outbox duplikat | Data ganda | Unique `event_id` di `processed_events`, handler idempotent |
| Scope creep ke fitur | Fase 0 tidak selesai | Gerbang: fitur hanya dimulai setelah kriteria penerimaan Fase 0 lulus |
| Rahasia ter-commit | Risiko keamanan | `.gitignore`, `.env.example` tanpa nilai asli, review PR |

## 13. Keputusan terbuka

| Topik | Pilihan | Rekomendasi |
|---|---|---|
| Manajer paket Python | pip-tools / uv / poetry | `uv` atau pip-tools dengan lockfile |
| Nginx di dev | Aktif / opsional | Opsional; dev memakai Vite proxy |
| Adminer/phpMyAdmin | Sertakan / tidak | Sertakan opsional untuk inspeksi DB |
| State UI web | Context / Zustand | TanStack Query + Zustand untuk auth/UI |
| Strategi DB test | Buat/hapus DB / transaksi rollback | Buat/hapus database test per sesi |
| Generate tipe API | Manual / OpenAPI generator | Manual dulu; generator sebagai P2 |
| Rate limit login | Aktif sekarang / nanti | P2, aktifkan sebelum demo publik |

## 14. Pemetaan ke task breakdown

| Requirement | Task terkait |
|---|---|
| F0-01–F0-04 | `BE-FND-01`, `FE-FND-01`, `FE-FND-10` |
| F0-05–F0-08 | `BE-FND-02` |
| F0-09–F0-16 | `BE-FND-01`, `BE-FND-03`, `BE-FND-04`, `BE-FND-05`, `BE-FND-09` |
| F0-17–F0-19 | `BE-FND-03`, `FE-FND-04`, `FE-FND-08`, `FE-FND-11` |
| F0-20–F0-21 | `BE-FND-06` |
| F0-22–F0-23 | `BE-FND-07`, `BE-FND-08` |
| F0-24–F0-25 | `BE-FND-10` |
| F0-26–F0-33 | `FE-FND-01`–`FE-FND-09`, `FE-FND-13` |
| F0-34–F0-40 | `FE-FND-10`–`FE-FND-13` |
| F0-41–F0-44 | `BE-FND-11`, `FE-FND-14` |
| F0-45–F0-46 | `tasks/README.md`, `tasks/frontend/design-system.md` |

## 15. Lampiran

### 15.1 Environment variable

| Variabel | Contoh | Keterangan |
|---|---|---|
| `FLASK_ENV` | `development` | Mode aplikasi |
| `SECRET_KEY` | `change-me` | Kunci Flask |
| `JWT_SECRET_KEY` | `change-me` | Kunci JWT |
| `JWT_ACCESS_TTL` | `900` | Detik access token |
| `JWT_REFRESH_TTL` | `604800` | Detik refresh token |
| `CORS_ORIGINS` | `http://localhost:5173` | Origin web yang diizinkan |
| `MYSQL_HOST` | `127.0.0.1` | Host MySQL XAMPP |
| `MYSQL_PORT` | `3306` | Port MySQL XAMPP |
| `MYSQL_USER` | `root` | User development lokal |
| `MYSQL_PASSWORD` | kosong | Password MySQL jika root memakai password |
| `DB_TPS_URL` | `mysql+pymysql://geprek_tps:pass@mysql/geprek_tps` | Koneksi TPS |
| `DB_OAS_URL` | `.../geprek_oas` | Koneksi OAS |
| `DB_KMS_URL` | `.../geprek_kms` | Koneksi KMS |
| `DB_MIS_URL` | `.../geprek_mis` | Koneksi MIS |
| `DB_DSS_URL` | `.../geprek_dss` | Koneksi DSS |
| `DB_ES_URL` | `.../geprek_es` | Koneksi ES |
| `DB_EIS_URL` | `.../geprek_eis` | Koneksi EIS |
| `VITE_API_BASE_URL` | `http://localhost:5000/api/v1` | Web |
| `API_BASE_URL` | `http://10.0.2.2:5000/api/v1` | Mobile (dart-define) |

### 15.2 Akun demo (development)

Semua password: `Geprek123!` — **hanya untuk demo lokal**.

| Email | Role | Cakupan |
|---|---|---|
| `superadmin@geprekjuara.test` | Super Admin | Semua |
| `owner@geprekjuara.test` | Owner | Semua |
| `admin.pusat@geprekjuara.test` | Admin Pusat | Semua |
| `finance@geprekjuara.test` | Finance | Semua |
| `procurement@geprekjuara.test` | Procurement | Semua |
| `gudang.pusat@geprekjuara.test` | Admin Gudang Pusat | Gudang Cikarang |
| `area.manager@geprekjuara.test` | Area Manager | Area Jakarta |
| `store.manager@geprekjuara.test` | Store Manager | Cabang Kemang |
| `staf.gudang@geprekjuara.test` | Staf Gudang Cabang | Cabang Kemang |
| `kasir@geprekjuara.test` | Kasir | Cabang Kemang |
| `pelanggan@geprekjuara.test` | Pelanggan | Data sendiri |

### 15.3 Data wilayah awal

| Tipe | Data |
|---|---|
| Area | Jakarta, Bandung |
| Cabang | Kemang (Jakarta), Tebet (Jakarta), Dago (Bandung) |
| Gudang pusat | Cikarang |

### 15.4 Perintah operasional

```powershell
cd backend
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
python wsgi.py

# web, terminal terpisah
cd web
npm install
npm run dev

# mobile, terminal terpisah (alamat HP fisik memakai IPv4 komputer)
cd mobile
flutter pub get
flutter run --dart-define=API_BASE_URL=http://192.168.1.23:5000/api/v1
```

### 15.5 Dokumen terkait

- PRD induk: [`PRD-sistem-informasi-ayam-geprek.md`](PRD-sistem-informasi-ayam-geprek.md)
- Design system web: [`tasks/frontend/design-system.md`](tasks/frontend/design-system.md)
- Mockup dashboard: [`mockup-dashboard.html`](mockup-dashboard.html)
- Task frontend: [`tasks/frontend/README.md`](tasks/frontend/README.md)
- Task backend: [`tasks/backend/README.md`](tasks/backend/README.md)

---

## 16. Riwayat

| Versi | Tanggal | Perubahan |
|---|---|---|
| 1.0 | 29 November 2026 | PRD Fase 0 dibuat: repo, database, backend, auth, event, web, mobile, kualitas, dokumentasi |
