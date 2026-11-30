# Frontend — EIS (Executive Information System)

Dashboard eksekutif yang cepat dibuka, dibaca dari snapshot KPI harian.

> Acuan UI: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-EIS-01 | Dashboard KPI: omzet, laba ringkas, food cost %, transaksi, AOV, pertumbuhan | I1 | P1 | FE-FND-06, FE-FND-09 | Kartu KPI dan grafik tren tampil; angka sesuai snapshot |
| FE-EIS-02 | Drill-down pusat → area → cabang → harian → transaksi | I2 | P1 | FE-EIS-01 | Klik baris/batang menelusuri level lebih dalam; level transaksi membaca TPS |
| FE-EIS-03 | Ranking area & cabang dengan penanda hijau/kuning/merah | I3 | P2 | FE-EIS-01 | Ranking bisa diurutkan; status warna sesuai ambang |
| FE-EIS-04 | Tren & perbandingan periode (bulan ini vs bulan lalu/tahun lalu) | I4 | P2 | FE-EIS-01 | Pilihan periode pembanding mengubah grafik |
| FE-EIS-05 | Peringatan eksekutif: cabang rugi, food cost naik, penjualan turun beruntun | I5 | P3 | FE-EIS-01 | Daftar peringatan dengan severity dan tautan drill-down |
| FE-EIS-06 | Ringkasan satu halaman + ekspor PDF | I6 | P3 | FE-EIS-01 | PDF terunduh dengan ringkasan KPI periode terpilih |

## Catatan teknis

- Dashboard membaca `kpi_snapshots`, bukan menghitung ulang dari TPS.
- Tampilkan waktu snapshot/sinkronisasi terakhir.
- Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html); token dan komponen mengikuti [design-system.md](design-system.md).
- Owner melihat semua; Area Manager hanya area sendiri (drill-down dibatasi).

## Perintah Arsitektur Modular Monolith

- Dashboard dan drill-down task ini berada di feature module `executive` dan membaca API `kpi_snapshots` milik EIS.
- EIS tidak menghitung ulang KPI dari TPS dan tidak mengimpor repository/model modul operasional; gunakan kontrak read-only snapshot.
- Komponen KPI, chart, filter, dan drill-down boleh memakai komponen bersama, tetapi mapping data dan scope tetap milik `executive`.
- Pembatasan Owner/Area Manager wajib diterapkan pada route, query, dan respons API; bukan hanya menyembunyikan elemen UI.
