# Backend — Executive (EIS)

Modul `executive` di database **`geprek_eis`**. Dashboard cepat dari snapshot KPI harian.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-EIS-01 | Skema EIS: `kpi_snapshots`, `kpi_targets`, `eis_alerts` | — | P1 | BE-FND-04 | Tabel snapshot, target, dan peringatan tersedia |
| BE-EIS-02 | Definisi KPI: omzet, food cost %, AOV, laba ringkas, pertumbuhan | I1 | P1 | BE-EIS-01 | Rumus sesuai PRD 5.7 dan hasil konsisten |
| BE-EIS-03 | Job snapshot KPI harian per pusat/area/cabang dari TPS + MIS | I1–I6 | P1 | BE-MIS-03, BE-EIS-02 | Snapshot terisi tiap hari dan bisa dipicu manual |
| BE-EIS-04 | Endpoint KPI + drill-down pusat→area→cabang→harian→transaksi | I1, I2 | P1 | BE-EIS-03 | Level transaksi membaca TPS lewat antarmuka baca |
| BE-EIS-05 | Ranking area/cabang, tren/perbandingan periode, peringatan | I3–I5 | P2 | BE-EIS-03 | Ranking dan tren benar; ambang peringatan bisa diatur |
| BE-EIS-06 | Ekspor ringkasan satu halaman ke PDF | I6 | P3 | BE-EIS-04 | PDF berisi ringkasan KPI periode terpilih |

## Catatan teknis

- Dashboard membaca `kpi_snapshots`, bukan menghitung ulang dari TPS.
- `kpi_snapshots`: `date`, `scope_type`, `scope_id`, `revenue`, `food_cost`, `opex`, `profit`, `orders_count`, `aov`.
- `kpi_targets` menyimpan target per scope/metrik/periode.
- `eis_alerts` menyimpan severity dan `acknowledged_by`.
