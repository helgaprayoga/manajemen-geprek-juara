# Frontend — MIS (Management Information System)

Laporan dibaca dari database MIS hasil sinkronisasi TPS. Setiap halaman menampilkan waktu sinkronisasi terakhir.

> Acuan UI: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-MIS-01 | Laporan penjualan: harian/mingguan/bulanan, per menu/cabang/area, ekspor CSV | M1 | P1 | FE-FND-06, FE-FND-09 | Filter periode dan dimensi bekerja; CSV terunduh |
| FE-MIS-02 | Laporan stok: terkini, minimum, mendekati kedaluwarsa | M2 | P1 | FE-FND-06 | Stok cabang sendiri tampil; item kritis ditandai |
| FE-MIS-03 | Laporan pengecualian: stok < minimum, void tinggi, selisih besar | M3 | P1 | FE-FND-06 | Daftar pengecualian dengan severity dan detail |
| FE-MIS-04 | Laporan food cost: pemakaian bahan vs penjualan | M4 | P2 | FE-FND-06 | Persentase food cost per periode/cabang benar |
| FE-MIS-05 | Perbandingan cabang: ranking omzet, food cost, retur | M5 | P2 | FE-FND-06 | Ranking bisa diurutkan; scope Area Manager benar |
| FE-MIS-06 | Performa supplier: ketepatan kirim, selisih, retur | M6 | P3 | FE-FND-06 | Metrik per supplier tampil dan bisa difilter |
| FE-MIS-07 | Laba rugi ringkas: pendapatan − food cost − biaya operasional | M7 | P3 | FE-FND-06 | Angka konsisten dengan KPI EIS untuk periode sama |
| FE-MIS-08 | Komponen filter periode + ekspor + timestamp sinkronisasi | M1–M7 | P1 | FE-FND-09 | Filter dipakai ulang di semua laporan; timestamp selalu terlihat |

## Catatan teknis

- Jangan query langsung ke TPS; semua dari endpoint MIS.
- Tampilkan catatan "data per <waktu sinkron>" agar selisih dengan TPS dipahami.
- Grafik memakai Recharts; tabel memakai TanStack Table.
- Scope: Store Manager satu cabang, Area Manager satu area, Finance/Owner semua.

## Perintah Arsitektur Modular Monolith

- Implementasi berada di feature module `reporting`; halaman MIS tidak boleh query langsung ke modul/database TPS.
- Semua data laporan, agregasi, snapshot, dan ekspor harus melalui API contract `reporting`, dengan timestamp sinkronisasi yang berasal dari sumber MIS.
- Komponen filter periode, tabel, chart, dan ekspor boleh dibagikan melalui `features/_shared`, tetapi aturan query dan mapping response tetap milik `reporting`.
- Permission dan scope laporan diterapkan pada route serta request; jangan mengandalkan filter UI saja.
