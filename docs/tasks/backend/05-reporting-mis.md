# Backend — Reporting (MIS)

Modul `reporting` di database **`geprek_mis`**. Mengisi tabel fakta/dimensi dari TPS lewat ETL, lalu menyajikan laporan M1–M7.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-MIS-01 | Skema MIS: `dim_branch`, `dim_menu`, `dim_item`, `dim_supplier` | — | P1 | BE-FND-04 | Dimensi tersalin dari TPS tanpa JOIN lintas database |
| BE-MIS-02 | ETL inkremental TPS→MIS + `etl_runs` (watermark, status, rows) | — | P1 | BE-MIS-01, BE-TPS-13 | Sinkronisasi mencatat watermark dan hasil per job |
| BE-MIS-03 | `fact_sales_daily`: tanggal, cabang, menu, qty, revenue, orders | M1 | P1 | BE-MIS-02 | Angka cocok dengan TPS untuk periode sama |
| BE-MIS-04 | `fact_stock_daily`, `fact_expense_daily` | M2, M4 | P1 | BE-MIS-02 | Saldo awal/akhir, pemakaian, penyesuaian, biaya tercatat |
| BE-MIS-05 | `fact_supplier_delivery`, `fact_exceptions` | M3, M6 | P2 | BE-MIS-02 | Ketepatan kirim, selisih, dan pengecualian terdeteksi |
| BE-MIS-06 | Endpoint laporan M1–M7 + filter cakupan role | M1–M7 | P1 | BE-MIS-03, BE-IDN-02 | Store Manager/Area Manager/Finance hanya melihat cakupannya |
| BE-MIS-07 | Ekspor CSV + `POST /reports/sync` (sinkron manual) | M1 | P1 | BE-MIS-02 | CSV terunduh; sinkron manual memicu ETL dan memperbarui timestamp |

## Catatan teknis

- Laporan membaca MIS, bukan TPS, agar tidak membebani TPS.
- Setiap respons menyertakan waktu sinkronisasi terakhir.
- Tidak ada JOIN lintas database; dimensi disalin saat sinkronisasi.
- `etl_runs` mencatat `job`, `watermark`, `status`, `rows`, `started_at`, `finished_at`.
