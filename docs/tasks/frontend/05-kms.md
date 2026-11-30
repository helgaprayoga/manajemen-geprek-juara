# Frontend — KMS (Knowledge Management System)

Perpustakaan SOP, resep, FAQ, pelatihan, pencarian, dan tag.

> Acuan UI: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-KMS-01 | Daftar artikel + filter kategori/jenis (SOP, resep, FAQ) | K1–K3 | P1 | FE-FND-06 | Daftar tampil dengan paginasi dan filter; hanya artikel aktif |
| FE-KMS-02 | Detail artikel + nomor versi + riwayat perubahan | K1 | P1 | FE-KMS-01 | Versi saat ini dan riwayat versi tampil |
| FE-KMS-03 | Editor artikel (Admin Pusat): buat, ubah, terbitkan versi | K1–K3 | P1 | FE-KMS-01 | Simpan artikel membuat versi baru; status terbit/draf jelas |
| FE-KMS-04 | Pencarian kata kunci + tag | K5 | P2 | FE-KMS-01 | Hasil pencarian relevan; tag bisa difilter |
| FE-KMS-05 | Modul pelatihan + kuis + progres belajar | K4 | P2 | FE-KMS-01 | Staf bisa mengerjakan kuis dan melihat skor/progres |
| FE-KMS-06 | Reader KMS di mobile kasir (SOP/FAQ) | K1, K3 | P2 | FE-FND-11 | Artikel bisa dibaca di mobile tanpa layout rusak |
| FE-KMS-07 | Halaman resep & standar porsi: takaran bumbu + foto referensi | K2 | P1 | FE-KMS-02 | Resep ayam geprek, sambal, dan takaran tampil dengan foto |

## Catatan teknis

- Konten hanya dikelola Admin Pusat; staf hanya membaca.
- Resep di KMS berupa teks dan foto referensi; data BOM operasional tetap di TPS (`menu_ingredients`).
- Editor mendukung teks kaya sederhana (heading, list, gambar) dan menyimpan versi.

## Perintah Arsitektur Modular Monolith

- Seluruh layar dan adapter task ini berada di feature module `knowledge` (`web/src/features/knowledge` atau `mobile/lib/features/knowledge`).
- KMS hanya mengelola artikel, FAQ, resep teks, versi, tag, dan pelatihan; data BOM operasional tetap dibaca melalui kontrak `catalog`/TPS.
- Modul pelanggan, kasir, atau laporan hanya memakai API read contract KMS; jangan mengimpor repository, model, atau state internal KMS.
- Aksi edit wajib mengikuti permission Admin Pusat dan versi artikel dari API.
