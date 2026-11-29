# Breakdown Task — Geprek Juara

Turunan dari [PRD Sistem Informasi Ayam Geprek Multi-Cabang](../PRD-sistem-informasi-ayam-geprek.md).
PRD dipecah menjadi task kecil per fitur. Urutan pengerjaan: **frontend dulu**, lalu **backend**.

> **Mulai dari sini:** [PRD Setup Awal (Fase 0)](../PRD-00-setup-awal-proyek.md) — wajib selesai sebelum task fitur dikerjakan.

## Struktur

```
tasks/
├── frontend/        # semua task web (React) + mobile (Flutter)
│   ├── design-system.md
│   ├── 00-fondasi.md
│   ├── 01-tps-kasir-mobile.md
│   ├── 02-tps-pelanggan-mobile.md
│   ├── 03-tps-web-manajemen.md
│   ├── 04-oas.md
│   ├── 05-kms.md
│   ├── 06-mis.md
│   ├── 07-dss.md
│   ├── 08-es.md
│   └── 09-eis.md
└── backend/         # semua task Flask + 7 database MySQL
    ├── 00-fondasi.md
    ├── 01-identity-oas.md
    ├── 02-tps-inti.md
    ├── 03-rantai-pasok.md
    ├── 04-knowledge.md
    ├── 05-reporting-mis.md
    ├── 06-decision-dss.md
    ├── 07-expert-es.md
    ├── 08-executive-eis.md
    └── 09-sinkronisasi-pengujian.md
```

## Konvensi

- **Prioritas:** `P1` wajib (MVP), `P2` sebaiknya ada, `P3` opsional.
- **ID task:** `FE-<kode>-nn` untuk frontend, `BE-<kode>-nn` untuk backend.
- **Depends:** task yang harus selesai lebih dulu (ID task lain atau kode PRD).
- **Kode PRD:** `T1–T13` (TPS), `O1–O4` (OAS), `K1–K5` (KMS), `M1–M7` (MIS), `D1–D5` (DSS), `E1–E4` (ES), `I1–I6` (EIS).
- Frontend memakai **mock API** sampai backend siap, supaya task frontend bisa jalan lebih dulu.
- **UI web** mengikuti [frontend/design-system.md](frontend/design-system.md) dan mockup [`../mockup-dashboard.html`](../mockup-dashboard.html); jangan menulis hex baru di komponen.
- Satu task selesai bila semua poin di kolom **Kriteria selesai** terpenuhi dan tampil di kedua ukuran layar (web) atau di perangkat target (mobile).

## Urutan besar

1. **Frontend fondasi** — kerangka web + mobile, auth, routing, komponen bersama.
2. **Frontend per sistem** — TPS → OAS → KMS → MIS → DSS → ES → EIS.
3. **Backend fondasi** — repo, XAMPP, 7 database, inisialisasi skema, event/outbox.
4. **Backend per modul** — identity/OAS → TPS → rantai pasok → knowledge → analitik.
5. **Sinkronisasi + pengujian** — job ETL/snapshot, outbox sweeper, test inti.

## Definition of Done umum

- Fitur sesuai kode PRD dan aturan role/cakupan.
- Bahasa antarmuka Indonesia, konsisten memakai komponen shadcn/ui (web) atau komponen bersama (mobile).
- Status loading, kosong, dan error ditangani.
- Aksi sensitif tercatat di audit log (backend).
- Tidak ada foreign key atau JOIN lintas database.
- Task ditutup dengan bukti: screenshot (UI) atau test lulus (backend).
