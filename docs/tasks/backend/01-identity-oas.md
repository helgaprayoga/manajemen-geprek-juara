# Backend — Identity & OAS

Modul `identity`, `workflow`, `workforce`, `announcement` di database **`geprek_oas`**.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-IDN-01 | Tabel `users`, `roles`, `permissions`, `role_permissions`, `user_roles` | — | P1 | BE-FND-03 | Role dan izin (`inventory.read`, dst.) bisa dipetakan |
| BE-IDN-02 | `user_assignments` + resolver cakupan `visible_branch_ids(user)` | — | P1 | BE-IDN-01 | Cakupan `all`/`warehouse`/`area`/`branch` menghasilkan filter data benar |
| BE-IDN-03 | Auth staf: `POST /auth/staff/login`, `POST /auth/refresh` (JWT, `actor_type=staff`) | — | P1 | BE-IDN-01 | Access token pendek + refresh; password ter-hash |
| BE-IDN-04 | Dekorator `@require("permission")` + cek izin di service | — | P1 | BE-IDN-03 | Endpoint menolak role tanpa izin (403) |
| BE-IDN-05 | Super Admin: CRUD user, role, penugasan cakupan | — | P1 | BE-IDN-02 | User staf dibuat/dinonaktifkan; penugasan tersimpan |
| BE-IDN-06 | `audit_logs` + penulisan aksi sensitif | — | P2 | BE-FND-06 | Approval, void, ubah harga/role, penyesuaian stok tercatat |
| BE-IDN-07 | `workflow`: `approvals`, `approval_rules`, inbox | O3 | P1 | BE-IDN-02 | Inbox per approver benar; aturan batas nilai bisa diubah tanpa kode |
| BE-IDN-08 | Mesin approval berjenjang + eskalasi + handler idempotent | O3 | P1 | BE-IDN-07 | Store Manager → Area Manager sesuai `threshold_amount` |
| BE-IDN-09 | `workforce`: `shifts`, `attendances`, `leave_requests` | O2, O4 | P1 | BE-IDN-01 | Shift per cabang; absen masuk/pulang; cuti dengan approval |
| BE-IDN-10 | `announcement`: `announcements`, `notifications` | O1 | P1 | BE-IDN-02 | Pengumuman ke area/cabang; notifikasi per user |
| BE-IDN-11 | Handler outbox OAS + `processed_events` | — | P1 | BE-FND-06 | Event dari TPS membuat approval/notifikasi tanpa duplikat |

## Catatan teknis

- Token berisi `actor_type`, role, dan cakupan agar cek izin tidak membaca OAS tiap request.
- Akun staf dibuat Super Admin; akun pelanggan ada di TPS (lihat `02-tps-inti.md`).
- Approval untuk objek TPS memakai referensi logis `ref_type` + `ref_id` dan `summary` (JSON).
- Alur lintas database: TPS → OAS (outbox) dan OAS → TPS (outbox), tanpa two-phase commit.
