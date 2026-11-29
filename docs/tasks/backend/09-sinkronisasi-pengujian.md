# Backend — Sinkronisasi & Pengujian

Job terjadwal (APScheduler) dan pengujian inti lintas modul.

## Sinkronisasi

| ID | Task | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|
| BE-SYNC-01 | Registry job APScheduler + konfigurasi interval dari env | P1 | BE-FND-01 | Job terdaftar saat app start; interval bisa diatur |
| BE-SYNC-02 | Job TPS→MIS tiap 15 menit + tombol sinkron manual | P1 | BE-MIS-02 | ETL berjalan terjadwal dan manual; `etl_runs` tercatat |
| BE-SYNC-03 | Job refresh fitur DSS harian (`menu_features`, prakiraan) | P1 | BE-DSS-07 | Fitur menu diperbarui harian |
| BE-SYNC-04 | Job snapshot KPI EIS harian | P1 | BE-EIS-03 | Snapshot pusat/area/cabang terisi tiap hari |
| BE-SYNC-05 | Penyapu outbox tiap menit (kirim ulang event gagal) | P1 | BE-FND-06 | Event gagal dikirim ulang; tidak ada duplikat |

## Pengujian

| ID | Task | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|
| BE-TEST-01 | Test stok: pembayaran mengurangi stok sesuai BOM; void mengembalikan | P1 | BE-TPS-09, BE-TPS-10 | Test lulus dan transaksi atomik |
| BE-TEST-02 | Test approval + outbox: event ganda tidak membuat approval ganda | P1 | BE-IDN-08, BE-FND-06 | Handler idempotent terbukti |
| BE-TEST-03 | Test rekomendasi: D1, D2, D3 (anggaran, ketersediaan, pedas) | P1 | BE-DSS-02, BE-DSS-03, BE-DSS-04 | Semua kriteria penerimaan D3 lulus |
| BE-TEST-04 | Test cakupan: dua cabang berbeda tidak saling melihat data | P1 | BE-IDN-02 | Store Manager cabang A tidak bisa membaca data cabang B |
| BE-TEST-05 | Test penerimaan umum PRD: pesanan ganda, konsistensi MIS/EIS vs TPS, tanpa FK/JOIN lintas DB | P1 | BE-MIS-03, BE-EIS-03 | Checklist kriteria penerimaan PRD 13 terpenuhi |

## Catatan teknis

- Fokus pengujian pada service dan aturan bisnis, bukan sekadar route.
- Gunakan fixture multi-database dari `BE-FND-11`; bersihkan data antar test.
- Untuk demo: jalankan `python wsgi.py` agar database/tabel dan seed disiapkan, lalu `flask sync all` untuk sinkronisasi awal MIS/EIS.
- Uji event yang gagal (matikan penerima sementara) untuk memastikan penyapu outbox bekerja.
