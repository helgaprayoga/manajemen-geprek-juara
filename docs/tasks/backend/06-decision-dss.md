# Backend — Decision (DSS)

Modul `decision` di database **`geprek_dss`**. Sistem menghitung dan merekomendasikan; keputusan tetap di manusia.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-DSS-01 | Skema DSS: `decision_params`, `menu_features`, `forecast_results`, `supplier_criteria`, `supplier_evaluations`, `price_simulations`, `menu_analysis`, `menu_recommendation_logs` | — | P1 | BE-FND-04 | Semua tabel dibuat dengan kolom sesuai PRD 9.6 |
| BE-DSS-02 | **D1** rekomendasi pesanan bahan: rata-rata bergerak N hari × BOM + stok pengaman | D1 | P1 | BE-DSS-01, BE-TPS-03 | Hasil per bahan bisa diubah user sebelum diajukan |
| BE-DSS-03 | **D2** pemilihan supplier SAW (harga/kualitas/ketepatan/jarak) | D2 | P1 | BE-DSS-01, BE-SUP-01 | Bobot bisa diubah; skor benefit/cost dihitung benar |
| BE-DSS-04 | **D3** rekomendasi menu pelanggan: filter batasan, skor SAW, susun paket, top 3, log | D3 | P1 | BE-DSS-01, BE-TPS-02 | Tidak melebihi anggaran, hanya menu tersedia, pedas ≤ toleransi |
| BE-DSS-05 | **D4** simulasi what-if harga + asumsi yang bisa diatur | D4 | P2 | BE-DSS-01 | Estimasi pendapatan/margin berubah sesuai input |
| BE-DSS-06 | **D5** menu engineering 4 kuadran (popularitas × margin) | D5 | P2 | BE-DSS-01 | Klasifikasi kuadran per menu benar |
| BE-DSS-07 | Refresh `menu_features` dari TPS (penjualan 30 hari, popularitas, margin) | D1, D3, D5 | P1 | BE-MIS-02 | Job harian dan manual memperbarui fitur menu |
| BE-DSS-08 | Cek ketersediaan menu ke TPS saat rekomendasi (antarmuka baca) | D3 | P1 | BE-TPS-13 | Menu tidak tersedia tidak pernah masuk paket |

## Catatan teknis

- D1 default: rata-rata 7 hari, stok pengaman 15% (bisa diubah di `decision_params`).
- D2 default bobot: harga 35%, kualitas 30%, ketepatan 25%, jarak 10%; harga & jarak = cost.
- D3: paket = 1 utama + 1 minuman + 1 tambahan per orang; ambil 3 teratas; catat ke `menu_recommendation_logs`.
- Cabang baru tanpa riwayat → popularitas diberi nilai netral.
