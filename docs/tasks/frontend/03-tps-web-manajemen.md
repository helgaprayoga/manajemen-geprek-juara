# Frontend — TPS Web Manajemen

Halaman web (React + shadcn/ui) untuk gudang, procurement, store manager, dan master data. Mencakup T6–T13.

> Acuan UI: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-GDG-01 | Dashboard stok cabang: saldo, stok minimum, mendekati kedaluwarsa | T6 | P1 | FE-FND-06 | Stok cabang sendiri tampil; item di bawah minimum ditandai |
| FE-GDG-02 | Form permintaan stok bahan kering + saran jumlah D1 | T6, D1 | P1 | FE-GDG-01 | Permintaan terkirim berstatus `menunggu_approval`; saran D1 bisa diubah |
| FE-GDG-03 | Daftar & detail permintaan stok + status approval | T6 | P1 | FE-GDG-02 | Status mengikuti keputusan approval dari OAS |
| FE-GDG-04 | Form Goods Receipt: jumlah diterima, kondisi, selisih | T7 | P1 | FE-GDG-03 | Stok bertambah setelah penerimaan; selisih tercatat sebagai retur/catatan |
| FE-GDG-05 | Pesanan bahan segar ke supplier resmi (harga kontrak) | T8 | P2 | FE-GDG-01 | Hanya supplier Approved yang melayani cabang bisa dipilih |
| FE-GDG-06 | Form stok opname + penyesuaian selisih | T10 | P2 | FE-GDG-01 | Selisih sistem vs hitung fisik tercatat dengan alasan |
| FE-GDG-07 | Delivery Order gudang pusat dari permintaan cabang | T9 | P2 | FE-GDG-03 | Permintaan disetujui bisa diproses menjadi pengiriman |
| FE-GDG-08 | Purchase Order ke supplier (Procurement) | T12 | P3 | FE-GDG-05 | PO dibuat, status, dan item tersimpan |
| FE-GDG-09 | Biaya operasional harian cabang (Store Manager) | T13 | P3 | FE-FND-06 | Pengeluaran kecil tercatat per kategori dan tanggal |
| FE-GDG-10 | Master data menu, kategori, harga, level pedas (Admin Pusat) | — | P1 | FE-FND-06 | CRUD menu dan harga; ketersediaan per cabang bisa diatur |
| FE-GDG-11 | Master data bahan/items + resep (BOM) | — | P1 | FE-FND-06 | Item dan komposisi resep bisa dikelola; validasi satuan dan takaran |
| FE-GDG-12 | Master data area, cabang, gudang | — | P1 | FE-FND-06 | CRUD wilayah dan gudang; struktur pusat → area → cabang |
| FE-GDG-13 | Usulan supplier baru + review berjenjang | — | P2 | FE-GDG-05 | Store Manager mengusulkan; Area Manager merekomendasi; Procurement memutuskan |
| FE-GDG-14 | Halaman persetujuan void (Store Manager) | T11 | P3 | FE-GDG-03 | Void menunggu tampil dan bisa disetujui/ditolak dengan catatan |

## Catatan teknis

- Semua daftar memakai paginasi dan filter query string.
- Form memakai React Hook Form + Zod; angka uang integer rupiah.
- Tampilkan waktu sinkronisasi terakhir pada halaman yang membaca MIS (bila relevan).
- Scope data: Staf Gudang/Store Manager hanya cabangnya; Admin Gudang Pusat hanya gudang pusat.

## Perintah Arsitektur Modular Monolith

- Implementasi wajib dipecah ke `web/src/features/inventory`, `distribution`, `procurement`, `workflow`, `sales`, `catalog`, dan `organization`; gunakan `features/_shared` hanya untuk komponen presentasi umum.
- `inventory` hanya mengelola saldo/mutasi/opname; `distribution` mengelola permintaan, pengiriman, dan penerimaan; `procurement` mengelola supplier dan PO; lintas modul dilakukan melalui API/event contract.
- Approval stok, PO, supplier, dan void hanya memakai inbox `workflow`; jangan menulis status approval langsung dari halaman TPS.
- Semua query, mutasi, form, dan adapter ditempatkan di module owner, dengan pagination/filter query string, permission route, dan scope cabang/gudang.
