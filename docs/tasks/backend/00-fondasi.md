# Backend — Fondasi

Kerangka Flask modular monolith, tujuh database, event/outbox, dan data demo.

| ID | Task | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|
| BE-FND-01 | Struktur repo `backend/app` + `create_app` + config dari env | P1 | — | Aplikasi start; config dev/prod terbaca dari environment |
| BE-FND-02 | XAMPP MySQL/MariaDB lokal; startup Python membuat tujuh database jika belum ada | P1 | BE-FND-01 | `python wsgi.py` menyiapkan `geprek_tps`, `_oas`, `_kms`, `_mis`, `_dss`, `_es`, `_eis` |
| BE-FND-03 | `SQLALCHEMY_BINDS` satu bind per database + Base model `__bind_key__` | P1 | BE-FND-02 | Model terikat ke database yang benar; sesi per bind berfungsi |
| BE-FND-04 | Inisialisasi tabel awal dengan SQLAlchemy `create_all()` saat startup | P1 | BE-FND-03 | Tabel yang belum ada dibuat pada bind yang benar; startup bisa diulang |
| BE-FND-05 | Core: error handler seragam, pagination, security, CORS | P1 | BE-FND-01 | Error `{error:{code,message,details}}`; CORS dibatasi domain web |
| BE-FND-06 | Event bus in-process + `outbox_events` + `processed_events` + penyapu | P1 | BE-FND-03 | Event lintas database terkirim; duplikat tidak diproses dua kali |
| BE-FND-07 | Seed data demo otomatis saat `python wsgi.py`; CLI `flask sync all` untuk sinkronisasi stub | P1 | BE-FND-08 | Startup mengisi data demo idempoten; sinkronisasi stub tersedia |
| BE-FND-08 | Seed data demo per database (TPS, OAS, KMS, DSS, ES) | P1 | BE-FND-03 | Data contoh tersedia sesuai PRD bagian 11 |
| BE-FND-09 | Konvensi API `/api/v1` + dokumentasi OpenAPI (flask-smorest) | P1 | BE-FND-01 | Swagger/OpenAPI tampil; field `snake_case` |
| BE-FND-10 | Helper audit log (tulis ke OAS lewat event setelah transaksi sumber) | P2 | BE-FND-06 | Aksi sensitif tercatat tanpa memblokir transaksi sumber |
| BE-FND-11 | Harness pytest + fixture multi-database + factory app | P1 | BE-FND-03 | Test bisa membuat dan membersihkan data di tujuh database |

## Catatan teknis

- Uang disimpan `BIGINT` (integer rupiah); jumlah barang `DECIMAL(12,3)`.
- Satu user MySQL per database; modul analitik memakai user baca-saja untuk TPS.
- Tidak ada foreign key lintas database; referensi logis divalidasi di service.
- Job terjadwal memakai APScheduler (lihat `09-sinkronisasi-pengujian.md`).
