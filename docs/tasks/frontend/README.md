# Task Frontend

Dua aplikasi:

- **Web** — React + TypeScript + Vite + Tailwind + **shadcn/ui**, untuk semua role manajemen dan gudang.
- **Mobile** — Flutter (Riverpod, Dio, go_router, flutter_secure_storage, ESC/POS), untuk **Kasir** dan **Pelanggan**.

## Daftar file

| File | Sistem | Fitur PRD |
|---|---|---|
| [00-fondasi.md](00-fondasi.md) | Fondasi | Shell web/mobile, auth, routing, API client, komponen bersama |
| [01-tps-kasir-mobile.md](01-tps-kasir-mobile.md) | TPS | T1–T3, T11 (kasir) |
| [02-tps-pelanggan-mobile.md](02-tps-pelanggan-mobile.md) | TPS | T4–T5 |
| [03-tps-web-manajemen.md](03-tps-web-manajemen.md) | TPS | T6–T13, master data |
| [04-oas.md](04-oas.md) | OAS | O1–O4 |
| [05-kms.md](05-kms.md) | KMS | K1–K5 |
| [06-mis.md](06-mis.md) | MIS | M1–M7 |
| [07-dss.md](07-dss.md) | DSS | D1–D5, D3 |
| [08-es.md](08-es.md) | ES | E1–E4 |
| [09-eis.md](09-eis.md) | EIS | I1–I6 |

## Design system

- [design-system.md](design-system.md) — token warna, tipografi, spasi, layout, spesifikasi komponen, dan aturan aksesibilitas. **Wajib diikuti semua task UI web.**
- Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html) — dashboard eksekutif (EIS) sebagai layar acuan.

## Urutan pengerjaan

1. `00-fondasi.md` — wajib selesai dulu.
2. TPS kasir + pelanggan (mobile) — alur inti demo.
3. TPS web manajemen — rantai pasok dan master data.
4. OAS → KMS → MIS → DSS → ES → EIS.

## Catatan

- Semua endpoint memakai awalan `/api/v1`, format JSON, nama field `snake_case`.
- Simpan token di `flutter_secure_storage` (mobile) dan memory + refresh (web).
- Web responsif: sidebar menjadi rail ikon di tablet, hilang di ponsel.
- Token dan komponen mengikuti [design-system.md](design-system.md); jangan menulis hex baru di komponen.
- Referensi visual: [design-system.md](design-system.md) dan [`../../mockup-dashboard.html`](../../mockup-dashboard.html).
