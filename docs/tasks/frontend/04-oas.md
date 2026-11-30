# Frontend — OAS (Office Automation System)

Approval, pengumuman, notifikasi, shift, absensi, cuti, dan administrasi user.

> Acuan UI: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-OAS-01 | Inbox persetujuan: daftar semua permintaan yang menunggu user | O3 | P1 | FE-FND-06 | Hanya approval untuk user tersebut yang tampil; filter jenis objek tersedia |
| FE-OAS-02 | Detail approval + tombol setujui/tolak + catatan | O3 | P1 | FE-OAS-01 | Keputusan terkirim dan status objek diperbarui |
| FE-OAS-03 | Riwayat approval + jejak berjenjang (Store Manager → Area Manager) | O3 | P2 | FE-OAS-02 | Level approval dan approver terlihat |
| FE-OAS-04 | Pengumuman: buat (Admin Pusat/Area Manager) + baca (staf) | O1 | P1 | FE-FND-06 | Pengumuman terkirim ke area/cabang yang dipilih; staf bisa membaca |
| FE-OAS-05 | Notifikasi in-app: lonceng, daftar, tandai dibaca | O1 | P1 | FE-FND-06 | Badge jumlah belum dibaca akurat; klik menandai dibaca |
| FE-OAS-06 | Jadwal shift: CRUD (Store Manager) + lihat (Kasir) | O2 | P1 | FE-FND-06 | Shift tersimpan per cabang; kasir melihat jadwalnya |
| FE-OAS-07 | Absensi & cuti web: rekap + setujui/tolak cuti | O4 | P2 | FE-FND-06 | Rekap absensi tampil; keputusan cuti mengubah status |
| FE-OAS-08 | Manajemen user & role (Super Admin) | — | P1 | FE-FND-06 | User staf bisa dibuat, dinonaktifkan, dan diberi role |
| FE-OAS-09 | Penugasan cakupan user (Super Admin): `all`/`warehouse`/`area`/`branch` | — | P1 | FE-OAS-08 | Cakupan tersimpan dan memengaruhi data yang terlihat saat login |
| FE-OAS-10 | Audit log viewer (Super Admin) | — | P2 | FE-OAS-08 | Aksi sensitif tampil dengan aktor, waktu, dan detail |

## Catatan teknis

- Inbox approval dipakai bersama oleh Store Manager, Area Manager, Procurement, dan Owner.
- Tampilkan status perantara (`menunggu_approval`) dengan jelas, termasuk bila keputusan belum kembali dari database lain.
- Notifikasi mobile (kasir) memakai komponen yang sama dengan FE-KSR-08.
- Penugasan cakupan memakai referensi logis ke id area/cabang/gudang (bukan foreign key).

## Perintah Arsitektur Modular Monolith

- Modul utama task ini adalah `identity`, `workflow`, `workforce`, dan `announcement`; setiap feature web/mobile harus berada di folder modul tersebut.
- Inbox approval menjadi kontrak publik `workflow`; modul TPS hanya mengirim permintaan dan membaca status, bukan mengubah approval secara langsung.
- Data user, role, audit, shift, cuti, pengumuman, dan notifikasi tidak boleh disimpan ulang sebagai state domain di modul lain.
- Guard permission, scope, loading/error state, dan mock adapter harus mengikuti kontrak backend OAS yang sama.
