# Geprek Juara — Sistem Informasi Manajemen

Monorepo untuk sistem informasi jaringan ayam geprek: backend Flask, web React, aplikasi Flutter, dan tujuh database MySQL/MariaDB.

## Komponen

- **Backend:** Flask, SQLAlchemy, JWT + RBAC, event outbox, dan health check tujuh database.
- **Web:** React + TypeScript + Vite + Tailwind CSS.
- **Mobile:** Flutter + Riverpod + Dio + go_router + secure token storage.
- **Database:** `geprek_tps`, `geprek_oas`, `geprek_kms`, `geprek_mis`, `geprek_dss`, `geprek_es`, `geprek_eis`.

## Menjalankan backend dengan MySQL lokal (Laragon/XAMPP)

1. Start **MySQL** di Laragon (tombol *Start All*) atau XAMPP Control Panel. Apache tidak diperlukan.
2. Pertama kali saja, siapkan virtual environment dan dependency:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

Kemudian, setiap kali menjalankan backend:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python wsgi.py
```

Secara default backend memakai MySQL lokal di `127.0.0.1:3306`, user `root`, dan password kosong — nilai default ini cocok untuk Laragon maupun XAMPP. Jika instance MySQL Anda memakai port, user, atau password lain, set environment berikut sebelum menjalankan backend:

```powershell
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "password-anda"
```

User root dipakai untuk development lokal.

Saat start, `wsgi.py` menggunakan SQLAlchemy `create_all()` untuk membuat tujuh database dan tabel yang belum ada, mengisi seed demo, lalu menjalankan Flask pada `0.0.0.0:5000`. Seed aman dijalankan ulang. Tidak ada langkah migrasi terpisah.

`create_all()` membuat tabel yang belum ada; ia tidak mengubah kolom pada tabel yang sudah ada. Untuk perubahan skema berikutnya, gunakan SQL `ALTER TABLE` yang eksplisit.

API: http://localhost:5000/api/v1 · Swagger: http://localhost:5000/api/v1/docs · Health: http://localhost:5000/api/v1/health.

## Menjalankan web

Di terminal PowerShell lain:

```powershell
cd web
npm install
npm run dev
```

Web berjalan di http://localhost:5173. Mode fixture tanpa backend dapat diaktifkan dengan membuat `web/.env.local` berisi:

```env
VITE_USE_MOCK=true
```

## Menjalankan mobile di HP melalui Wireless debugging

Pastikan HP dan komputer berada di Wi-Fi yang sama. Jalankan `ipconfig` di komputer dan catat IPv4 adapter Wi-Fi. Izinkan Python di Windows Firewall untuk jaringan Private pada port `5000`.

Pastikan HP muncul di `flutter devices`, lalu jalankan dari terminal mobile:

```powershell
cd mobile
flutter pub get
   flutter run --dart-define=API_BASE_URL=http://192.168.1.23:5000/api/v1
```

Ganti `192.168.1.23` dengan IPv4 komputer. Jika ada lebih dari satu device, tambahkan `-d DEVICE_ID`. Dari HP fisik, jangan gunakan `localhost`, `127.0.0.1`, atau `10.0.2.2`; `10.0.2.2` khusus Android emulator. Build debug/profile mengizinkan HTTP lokal, sedangkan release tidak.

Untuk mencoba fixture mobile tanpa backend:

```powershell
flutter run --dart-define=USE_MOCK=true
```

## Akun demo

Password semua akun: **`Geprek123!`**.

| Peran | Email |
|---|---|
| Owner | `owner@geprekjuara.test` |
| Admin Pusat | `admin.pusat@geprekjuara.test` |
| Finance | `finance@geprekjuara.test` |
| Procurement | `procurement@geprekjuara.test` |
| Gudang Pusat | `gudang.pusat@geprekjuara.test` |
| Area Manager | `area.manager@geprekjuara.test` |
| Store Manager | `store.manager@geprekjuara.test` |
| Staf Gudang | `staf.gudang@geprekjuara.test` |
| Kasir | `kasir@geprekjuara.test` |
| Pelanggan | `pelanggan@geprekjuara.test` |

## Verifikasi

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\ruff check app tests
.\.venv\Scripts\ruff format --check app tests

cd ..\web
npm run lint

cd ..\mobile
flutter analyze
flutter test
```

## Dokumentasi

- `docs/PRD-sistem-informasi-ayam-geprek.md` — PRD utama.
- `docs/PRD-00-setup-awal-proyek.md` — PRD setup awal.
- `docs/tasks/README.md` — backlog dan urutan pengerjaan.
- `docs/tasks/frontend/design-system.md` — token dan pedoman UI.
- `docs/mockup-dashboard.html` — referensi visual.
