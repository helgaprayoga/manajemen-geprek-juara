# PRD: Sistem Informasi Terintegrasi Ayam Geprek Multi-Cabang

| | |
|---|---|
| **Nama kerja** | Geprek Juara (Sistem Informasi Ayam Geprek) |
| **Versi** | 1.0 (Draft) |
| **Tanggal** | 28 November 2026 |
| **Konteks** | Tugas mata kuliah Manajemen Sistem Informasi |
| **Menggantikan** | `role-erp-ayam-geprek.md`, `perencanaan-sistem-informasi-ayam-geprek.md`, dan PRD v1.0 |
| **Perubahan utama** | Database dipisah per sistem: tujuh database (TPS, OAS, KMS, MIS, DSS, ES, EIS). Lihat bagian 9 |

---

## 1. Ringkasan

Geprek Juara adalah sistem informasi terintegrasi untuk jaringan ayam geprek yang punya banyak cabang di beberapa kota. Sistem ini bukan ERP murni, melainkan gabungan **tujuh jenis sistem informasi** menurut tingkat organisasi: TPS, OAS, KMS, MIS, DSS, ES, dan EIS. **Setiap sistem punya database sendiri** dengan tabel-tabelnya sendiri. Data transaksi dicatat sekali di TPS, lalu mengalir ke sistem lain lewat sinkronisasi dan event.

Sistem punya dua platform:

- **Mobile (Flutter)**: untuk **Kasir** dan **Pelanggan**.
- **Web (Flask + React)**: untuk semua role manajemen dan gudang.

Arsitektur: **modular monolith** dengan satu backend Flask yang terhubung ke **tujuh database MySQL**.

## 2. Tujuan dan non-tujuan

### Tujuan

1. Memperlihatkan ketujuh sistem informasi bekerja bersama dalam satu studi kasus, masing-masing dengan penyimpanan data sendiri.
2. Mengelola operasional multi-cabang: penjualan, stok, distribusi bahan, supplier, dan approval berjenjang.
3. Memberi kasir aplikasi POS yang mencetak tiket dapur, dan memberi pelanggan aplikasi untuk memesan serta mendapat rekomendasi menu.
4. Memberi manajemen laporan, analisis, dan dashboard dengan cakupan data sesuai jabatan.

### Non-tujuan (di luar cakupan tugas)

- Payment gateway sungguhan (QRIS hanya dicatat kasir, bukan terintegrasi).
- Push notification, mode offline, layar dapur (KDS), dan pengiriman ke alamat pelanggan (hanya makan di tempat dan bawa pulang).
- Akuntansi lengkap (jurnal, neraca), payroll, dan integrasi aplikasi ojek online.
- Transaksi terdistribusi (two-phase commit) antar database. Konsistensi lintas database memakai event dan outbox (bagian 9.4).
- Multi-bahasa (antarmuka berbahasa Indonesia saja).

## 3. Pengguna dan role

Role **Regional Manager** dan **Dapur** tidak ada. Dapur bekerja dari tiket kertas yang dicetak kasir.

| Role | Platform | Cakupan data | Tugas utama |
|---|---|---|---|
| Super Admin | Web | Semua | Kelola akun, role, dan penugasan |
| Owner | Web | Semua (lihat), approval puncak | Dashboard eksekutif, simulasi, keputusan strategis |
| Admin Pusat | Web | Semua | Master data (menu, harga, resep, area, cabang), konten KMS, aturan ES, pengumuman |
| Finance | Web | Semua | Laporan keuangan dan rekap biaya |
| Procurement | Web | Semua | Supplier resmi, harga kontrak, PO, pemilihan supplier |
| Admin Gudang Pusat | Web | Gudang pusat | Proses permintaan stok cabang dan pengiriman |
| Area Manager | Web (responsif) | Satu area | Pantau cabang, approval pengecualian, rekomendasi supplier |
| Store Manager | Web | Satu cabang | Approval pesanan bahan, shift staf, laporan cabang, usul supplier |
| Staf Gudang Cabang | Web | Satu cabang | Permintaan bahan, penerimaan barang, stok opname |
| Kasir | Mobile | Satu cabang | POS, pesanan pelanggan, cetak tiket dan struk, absensi |
| Pelanggan | Mobile | Data milik sendiri, menu publik | Lihat menu, rekomendasi menu, pesan, riwayat |

## 4. Struktur wilayah dan cakupan data

```
Pusat
 â””â”€â”€ Area (satu kota atau gabungan kota terdekat)
      â””â”€â”€ Cabang
```

Setiap user staf ditugaskan lewat tabel `user_assignments`:

| `scope_type` | `scope_id` | Dipakai oleh |
|---|---|---|
| `all` | kosong | Owner, Admin Pusat, Finance, Procurement, Super Admin |
| `warehouse` | id gudang pusat | Admin Gudang Pusat |
| `area` | id area | Area Manager |
| `branch` | id cabang | Store Manager, Staf Gudang Cabang, Kasir |

Pelanggan tidak memakai `user_assignments`. Mereka hanya mengakses data pesanan milik sendiri dan menu publik per cabang.

Area Manager tidak terikat satu cabang. Ia berpindah tampilan antar cabang di areanya lewat pemilih cabang, atau melihat rekap gabungan satu area.

Setiap akses data dicek dua lapis: **izin** (boleh melakukan aksi ini?) dan **cakupan** (data cabang atau area ini termasuk milik user?).

## 5. Kebutuhan fungsional

Prioritas: **P1** wajib (MVP), **P2** sebaiknya ada, **P3** opsional.

### 5.1 TPS (Transaction Processing System)

Database: `geprek_tps`.

| Kode | Fitur | Deskripsi dan aturan | Role | Platform | Prio |
|---|---|---|---|---|---|
| T1 | POS kasir | Pilih menu, hitung total, catat pembayaran tunai atau QRIS (dicatat manual) | Kasir | Mobile | P1 |
| T2 | Cetak tiket dapur dan struk | Setelah pesanan dibuat, tiket dicetak di printer dapur dan struk untuk pelanggan. Mode demo: pratinjau di layar bila printer tidak tersedia | Kasir | Mobile | P1 |
| T3 | Pesanan pelanggan masuk | Kasir melihat pesanan dari aplikasi pelanggan, mengonfirmasi, mencatat pembayaran, lalu tiket tercetak | Kasir | Mobile | P1 |
| T4 | Pemesanan oleh pelanggan | Pilih cabang, masukkan menu ke keranjang, pilih makan di tempat atau bawa pulang, kirim pesanan | Pelanggan | Mobile | P1 |
| T5 | Riwayat dan status pesanan | Pelanggan melihat status pesanan dan riwayat | Pelanggan | Mobile | P1 |
| T6 | Permintaan stok bahan kering | Pengajuan ke gudang pusat, approval berjenjang | Staf Gudang Cabang | Web | P1 |
| T7 | Penerimaan barang (Goods Receipt) | Cek jumlah dan kondisi, stok bertambah otomatis, selisih dicatat | Staf Gudang Cabang | Web | P1 |
| T8 | Pesanan bahan segar ke supplier | Hanya ke Approved Supplier yang melayani cabang tersebut, harga sesuai kontrak | Staf Gudang Cabang | Web | P2 |
| T9 | Pengiriman dari gudang pusat (Delivery Order) | Proses permintaan cabang menjadi pengiriman | Admin Gudang Pusat | Web | P2 |
| T10 | Stok opname | Hitung fisik dan penyesuaian selisih stok | Staf Gudang Cabang | Web | P2 |
| T11 | Void dan refund | Pembatalan transaksi dengan alasan dan approval | Kasir â†’ Store Manager | Mobile + Web | P3 |
| T12 | Purchase Order ke supplier | PO untuk stok gudang pusat | Procurement | Web | P3 |
| T13 | Biaya operasional harian | Catat pengeluaran kecil cabang | Store Manager | Web | P3 |

### 5.2 OAS (Office Automation System)

Database: `geprek_oas`. Berisi akun dan role staf, approval, shift, absensi, cuti, pengumuman, dan notifikasi.

| Kode | Fitur | Deskripsi dan aturan | Role | Platform | Prio |
|---|---|---|---|---|---|
| O1 | Pengumuman dan notifikasi | Pusat atau area mengirim pengumuman ke area atau cabang. Notifikasi di dalam aplikasi untuk approval dan stok menipis | Admin Pusat, Area Manager (kirim); staf (baca) | Web + Mobile (kasir) | P1 |
| O2 | Jadwal shift | Store Manager menyusun shift staf cabang. Kasir melihat jadwalnya | Store Manager, Kasir | Web + Mobile | P1 |
| O3 | Inbox persetujuan | Satu halaman berisi semua permintaan yang menunggu approval user tersebut | Store Manager, Area Manager, Procurement, Owner | Web | P1 |
| O4 | Absensi dan cuti | Absen masuk dan pulang dari aplikasi kasir, pengajuan cuti dengan approval Store Manager | Kasir, staf cabang, Store Manager | Mobile + Web | P2 |

Dihapus dari rencana: kalender dan agenda, dokumen dan template, pesan internal.

### 5.3 KMS (Knowledge Management System)

Database: `geprek_kms`.

| Kode | Fitur | Deskripsi dan aturan | Role | Prio |
|---|---|---|---|---|
| K1 | Perpustakaan SOP | SOP masak, kebersihan, kasir, K3, dengan nomor versi dan riwayat perubahan | Admin Pusat (kelola), semua staf (baca) | P1 |
| K2 | Resep dan standar porsi | Resep ayam geprek, sambal, takaran bumbu, foto referensi | Admin Pusat (kelola), staf (baca) | P1 |
| K3 | FAQ dan troubleshooting | Pertanyaan umum dan solusi, misalnya kasir error atau printer tidak terhubung | Admin Pusat (kelola), staf (baca) | P1 |
| K4 | Modul pelatihan | Materi training crew baru, kuis sederhana, progres belajar | Admin Pusat (kelola), staf | P2 |
| K5 | Pencarian dan tag | Cari artikel berdasarkan kata kunci dan kategori | Semua staf | P2 |

Dihapus dari rencana: pengalaman cabang (lessons learned). Konten KMS hanya dikelola Admin Pusat.

### 5.4 MIS (Management Information System)

Database: `geprek_mis`. Laporan dibaca dari database MIS (tabel fakta dan dimensi) yang diisi dari TPS lewat sinkronisasi terjadwal (bagian 9.3). Cakupan data mengikuti role (cabang atau area). Setiap laporan menampilkan waktu sinkronisasi terakhir, dan Admin Pusat bisa memicu sinkronisasi manual.

| Kode | Fitur | Deskripsi | Role | Prio |
|---|---|---|---|---|
| M1 | Laporan penjualan | Harian, mingguan, bulanan; per menu, cabang, area; ekspor CSV | Store Manager, Area Manager, Finance | P1 |
| M2 | Laporan stok | Stok terkini, stok minimum, barang mendekati kedaluwarsa | Store Manager, Area Manager, Staf Gudang | P1 |
| M3 | Laporan pengecualian | Menandai kondisi tidak normal: stok di bawah minimum, void tinggi, selisih stok besar | Store Manager, Area Manager | P1 |
| M4 | Laporan food cost | Pemakaian bahan dibanding penjualan | Store Manager, Area Manager, Finance | P2 |
| M5 | Perbandingan cabang | Ranking cabang berdasarkan penjualan, food cost, retur | Area Manager | P2 |
| M6 | Performa supplier | Ketepatan kirim, selisih jumlah, retur | Procurement, Area Manager | P3 |
| M7 | Laba rugi ringkas | Pendapatan dikurangi food cost dan biaya operasional per cabang | Finance, Area Manager | P3 |

### 5.5 DSS (Decision Support System)

Database: `geprek_dss`. Manusia tetap yang memutuskan. Sistem hanya menghitung dan merekomendasikan. D1, D3, dan D5 memakai tabel fitur di database DSS (misalnya `menu_features`) yang diperbarui dari TPS. Ketersediaan menu saat rekomendasi dicek langsung ke TPS lewat antarmuka baca.

| Kode | Fitur | Metode | Role | Platform | Prio |
|---|---|---|---|---|---|
| D1 | Rekomendasi jumlah pesanan bahan | Rata-rata bergerak penjualan N hari terakhir Ã— resep (BOM) + stok pengaman | Staf Gudang, Store Manager, Admin Gudang Pusat | Web | P1 |
| D2 | Pemilihan supplier | Pembobotan kriteria (SAW): harga, kualitas, ketepatan, jarak | Procurement | Web | P1 |
| D3 | **Rekomendasi menu untuk pelanggan** | Filter batasan, skor SAW, susun paket dalam anggaran (lihat 5.5.1) | Pelanggan | Mobile | P1 |
| D4 | Simulasi what-if harga | Ubah harga atau diskon, lihat estimasi pendapatan dan margin dengan asumsi yang bisa diatur | Admin Pusat, Owner | Web | P2 |
| D5 | Analisis menu | Menu engineering 4 kuadran (popularitas Ã— margin) | Area Manager, Admin Pusat | Web | P2 |

Dihapus dari rencana: penilaian lokasi cabang baru.

**D1.** Parameter bisa diatur (tabel `decision_params`): jumlah hari rata-rata (default 7) dan persentase stok pengaman (default 15%). Hasilnya jumlah yang disarankan per bahan, bisa diubah user sebelum diajukan.

**D2.** Bobot default (contoh, tabel `supplier_criteria`): harga 35%, kualitas 30%, ketepatan kirim 25%, jarak 10%. Bobot bisa diubah Procurement. Harga dan jarak diperlakukan sebagai kriteria biaya (makin kecil makin baik), sisanya kriteria manfaat. Skor kualitas dan ketepatan diambil dari data penerimaan barang di TPS.

#### 5.5.1 Rekomendasi menu untuk pelanggan (D3)

**Tujuan:** pelanggan yang bingung memilih menu mendapat saran paket sesuai selera dan anggaran.

**Input pelanggan:**

| Input | Keterangan |
|---|---|
| Cabang | Menu dan ketersediaan mengikuti cabang |
| Anggaran maksimum | Total dalam rupiah |
| Jumlah orang | Anggaran dibagi per orang |
| Toleransi pedas | Level 0 sampai 5 |
| Kategori yang diinginkan | Ayam (utama), minuman, tambahan (opsional) |
| Prioritas | Hemat, porsi besar, atau favorit (menentukan bobot skor) |

**Proses:**

1. **Filter batasan keras**: menu tersedia di cabang, level pedas tidak melebihi toleransi, harga masuk akal terhadap anggaran per orang.
2. **Skor tiap menu (SAW)**: kriteria kecocokan pedas (makin dekat ke toleransi makin baik), harga (biaya), dan popularitas (jumlah terjual 30 hari terakhir, dari `menu_features`). Bobot mengikuti prioritas.
3. **Susun paket**: satu menu utama + satu minuman + satu tambahan (sesuai kategori yang dipilih) per orang, dengan total tidak melebihi anggaran.
4. **Urutkan** paket berdasarkan total skor dan ambil 3 teratas.

**Output:** tiga paket, masing-masing berisi daftar menu, total harga, sisa anggaran, dan alasan singkat (misalnya "pedas sesuai level 3, total Rp..., menu terlaris minggu ini"). Tombol **Pesan paket ini** memasukkan isi paket ke keranjang. Setiap permintaan dicatat di `menu_recommendation_logs`.

**Kasus khusus:**

- Tidak ada paket yang memenuhi: tampilkan opsi terdekat dan sarankan menaikkan anggaran.
- Cabang baru tanpa riwayat penjualan: nilai popularitas diberi nilai netral.

**Kriteria penerimaan:** rekomendasi tidak pernah melebihi anggaran, tidak memuat menu yang tidak tersedia di cabang, dan tidak memuat menu yang lebih pedas dari toleransi.

### 5.6 ES (Expert System)

Database: `geprek_es`. Berbasis aturan IF-THEN. Aturan disimpan di database ES, sedangkan fakta (stok, penjualan) dibaca dari TPS lewat antarmuka baca saat konsultasi. Komponen yang akan dijelaskan di laporan: basis pengetahuan (`es_rules`), mesin inferensi (forward chaining), antarmuka, dan fasilitas penjelasan (alasan kenapa saran muncul).

| Kode | Fitur | Deskripsi | Role | Prio |
|---|---|---|---|---|
| E1 | Stok kritis dan hampir kedaluwarsa | Rekomendasi tindakan: percepat permintaan stok, gunakan FIFO, buat promo | Store Manager, Staf Gudang | P1 |
| E2 | Pemeriksaan kualitas bahan segar | Pengecekan ciri fisik saat barang datang, hasilnya terima, tolak, atau retur | Staf Gudang Cabang | P1 |
| E3 | Diagnosa penjualan turun | Sistem membaca data penjualan dan stok lalu menampilkan kemungkinan penyebab dan saran | Store Manager, Area Manager | P2 |
| E4 | Troubleshooting peralatan dapur | Gejala kerusakan, dugaan penyebab, langkah awal | Store Manager | P3 |

Aturan dikelola Admin Pusat. Contoh (nilai batas hanya ilustrasi, harus disesuaikan dengan SOP):

- **R1**: JIKA transaksi turun lebih dari 20% dibanding minggu lalu DAN menu terlaris kosong dua hari atau lebih, MAKA penyebab: ketersediaan menu; saran: ajukan permintaan stok darurat.
- **R2**: JIKA bahan segar berbau tidak normal ATAU suhu di atas batas SOP, MAKA keputusan: tolak dan buat retur.
- **R3**: JIKA sisa umur simpan di bawah batas tertentu DAN stok masih banyak, MAKA saran: gunakan lebih dulu (FIFO) dan pertimbangkan promo.

### 5.7 EIS (Executive Information System)

Database: `geprek_eis`. Dashboard dibaca dari `kpi_snapshots` yang diisi terjadwal tiap hari, supaya cepat dibuka. Level drill-down terakhir (transaksi) membaca TPS lewat antarmuka baca.

| Kode | Fitur | Deskripsi | Role | Prio |
|---|---|---|---|---|
| I1 | Dashboard KPI | Omzet, laba ringkas, food cost %, jumlah transaksi, rata-rata nilai pesanan, pertumbuhan | Owner, Finance | P1 |
| I2 | Drill-down | Pusat â†’ area â†’ cabang â†’ harian â†’ transaksi | Owner, Area Manager (area sendiri) | P1 |
| I3 | Ranking area dan cabang | Tabel atau peta dengan penanda hijau, kuning, merah | Owner | P2 |
| I4 | Tren dan perbandingan periode | Bulan ini dibanding bulan lalu atau tahun lalu | Owner, Finance | P2 |
| I5 | Peringatan eksekutif | Indikator merah: cabang rugi, food cost naik, penjualan turun beruntun | Owner | P3 |
| I6 | Ringkasan satu halaman | Ekspor ringkasan ke PDF | Owner | P3 |

**Definisi KPI:**

| KPI | Rumus |
|---|---|
| Omzet | Jumlah total pesanan berstatus selesai dan sudah dibayar |
| Food cost % | Biaya bahan terpakai Ã· omzet Ã— 100 |
| Rata-rata nilai pesanan | Omzet Ã· jumlah pesanan |
| Laba ringkas | Omzet âˆ’ biaya bahan terpakai âˆ’ biaya operasional |
| Pertumbuhan | (Omzet periode ini âˆ’ omzet periode pembanding) Ã· omzet periode pembanding Ã— 100 |

## 6. Alur bisnis utama

### 6.1 Penjualan di kasir

1. Kasir membuat pesanan di aplikasi dan memilih menu.
2. Kasir mencatat pembayaran (tunai atau QRIS).
3. Aplikasi mencetak **tiket dapur** (dan struk). Dapur memasak dari kertas tiket.
4. Kasir menandai pesanan selesai setelah diserahkan.
5. Saat pembayaran tercatat, stok bahan cabang berkurang otomatis berdasarkan resep (BOM) menu. Pesanan dan stok sama-sama ada di database TPS, jadi keduanya tersimpan dalam satu transaksi.

### 6.2 Pesanan dari aplikasi pelanggan

1. Pelanggan memilih cabang dan menu (atau memakai rekomendasi D3), lalu mengirim pesanan. Status: `pending`.
2. Pesanan muncul di aplikasi kasir cabang tersebut.
3. Kasir mengonfirmasi, mencatat pembayaran, dan tiket dapur tercetak. Status: `confirmed`.
4. Kasir menandai `ready` saat pesanan siap, lalu `completed` saat diambil.
5. Kasir bisa menolak pesanan (`cancelled`) dengan alasan, misalnya menu habis.
6. Aplikasi pelanggan memperbarui status secara berkala (polling).

Pembayaran pelanggan dicatat langsung oleh kasir pada saat konfirmasi (di luar cakupan: pembayaran online).

### 6.3 Bahan kering (bumbu, tepung, minyak, kemasan)

1. Staf Gudang Cabang membuat permintaan stok di TPS (bisa memakai saran D1). Status: `menunggu_approval`.
2. Permintaan masuk ke inbox OAS. Store Manager menyetujui.
3. Area Manager ikut menyetujui hanya bila nilai melewati batas atau di luar jatah normal.
4. Keputusan approval kembali ke TPS dan mengubah status permintaan. Admin Gudang Pusat memproses dan membuat pengiriman.
5. Staf Gudang Cabang melakukan Goods Receipt. Selisih dicatat sebagai retur atau catatan.

### 6.4 Bahan segar (ayam, sayur, cabai)

1. Procurement menetapkan **Approved Supplier** dan harga kontrak per wilayah layanan.
2. Staf Gudang Cabang memesan dari supplier resmi yang melayani cabangnya.
3. Store Manager menyetujui (Area Manager bila melewati batas).
4. Supplier mengirim langsung ke cabang.
5. Staf Gudang Cabang melakukan Goods Receipt, dibantu pemeriksaan kualitas (E2).

### 6.5 Usulan supplier baru

1. Store Manager membuat usulan (nama, kontak, harga penawaran, alasan).
2. Area Manager memberi rekomendasi.
3. Procurement menilai (dibantu D2) lalu menyetujui atau menolak.
4. Bila disetujui, supplier masuk daftar Approved Supplier.

### 6.6 Aturan approval

Satu mesin approval umum (modul `workflow`, database OAS) dipakai oleh semua objek, termasuk objek yang datanya ada di TPS. Batas nilai disimpan di tabel `approval_rules`, jadi bisa diubah tanpa mengubah kode. Alur antar database dijelaskan di 9.4.

| Objek | Pembuat | Approval | Eskalasi |
|---|---|---|---|
| Permintaan stok | Staf Gudang | Store Manager | + Area Manager jika nilai di atas batas atau di luar jatah |
| Pesanan bahan segar | Staf Gudang | Store Manager | + Area Manager jika nilai di atas batas |
| Void atau refund | Kasir | Store Manager | tidak ada |
| Cuti | Staf cabang | Store Manager | tidak ada |
| Usulan supplier | Store Manager | Area Manager (rekomendasi) â†’ Procurement (putusan) | tidak ada |

## 7. Matriks role Ã— sistem

**â—** akses utama, **â—‹** akses terbatas (lihat atau sebagian fitur), **-** tidak ada.

| Role | TPS | OAS | KMS | MIS | DSS | ES | EIS |
|---|---|---|---|---|---|---|---|
| Super Admin | - | â—‹ | - | - | - | - | - |
| Owner | - | â—‹ | â—‹ | â—‹ | â— | - | â— |
| Admin Pusat | â—‹ | â— | â— | â—‹ | â—‹ | â— | â—‹ |
| Finance | â—‹ | â—‹ | â—‹ | â— | â—‹ | - | â— |
| Procurement | â— | â—‹ | â—‹ | â— | â— | â—‹ | - |
| Admin Gudang Pusat | â— | â—‹ | â—‹ | â—‹ | â—‹ | â—‹ | - |
| Area Manager | â—‹ | â— | â—‹ | â— | â— | â—‹ | â— |
| Store Manager | â— | â— | â—‹ | â— | â—‹ | â— | - |
| Staf Gudang Cabang | â— | â—‹ | â—‹ | â—‹ | â—‹ | â—‹ | - |
| Kasir | â— | â—‹ | â—‹ | - | - | - | - |
| Pelanggan | â— (pesan) | - | - | - | â— (rekomendasi menu) | - | - |

## 8. Arsitektur

### 8.1 Gambaran

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”     â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ Flutter (mobile)   â”‚     â”‚ React + shadcn/ui (web)  â”‚
â”‚ Kasir | Pelanggan  â”‚     â”‚ Manajemen dan gudang     â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜     â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
          â”‚      REST API (JSON, JWT)   â”‚
          â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                         â–¼
        â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
        â”‚  Flask: MODULAR MONOLITH            â”‚
        â”‚  identity | sales | inventory | ... â”‚
        â”‚  (satu aplikasi, banyak modul)      â”‚
        â””â”€â”€â”¬â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”¬â”€â”€â”˜
           â–¼     â–¼     â–¼     â–¼     â–¼     â–¼     â–¼
        â”Œâ”€â”€â”€â”€â”€â”â”Œâ”€â”€â”€â”€â”€â”â”Œâ”€â”€â”€â”€â”€â”â”Œâ”€â”€â”€â”€â”€â”â”Œâ”€â”€â”€â”€â”€â”â”Œâ”€â”€â”€â”€â”€â”â”Œâ”€â”€â”€â”€â”€â”
        â”‚ TPS â”‚â”‚ OAS â”‚â”‚ KMS â”‚â”‚ MIS â”‚â”‚ DSS â”‚â”‚ ES  â”‚â”‚ EIS â”‚
        â””â”€â”€â”€â”€â”€â”˜â””â”€â”€â”€â”€â”€â”˜â””â”€â”€â”€â”€â”€â”˜â””â”€â”€â”€â”€â”€â”˜â””â”€â”€â”€â”€â”€â”˜â””â”€â”€â”€â”€â”€â”˜â””â”€â”€â”€â”€â”€â”˜
             MySQL 8: satu server, tujuh database
```

### 8.2 Stack teknologi

Bagian yang ditentukan: Flutter, Flask, MySQL, shadcn/ui, modular monolith, dan database terpisah per sistem. Sisanya adalah pilihan yang direkomendasikan untuk tugas ini.

| Lapisan | Pilihan | Alasan singkat |
|---|---|---|
| Mobile | Flutter (Dart), Riverpod, Dio, go_router, flutter_secure_storage | State management ringan, klien HTTP matang, token disimpan aman |
| Cetak tiket | Paket ESC/POS untuk printer thermal Bluetooth (misalnya `esc_pos_utils_plus`) | Printer kasir umumnya thermal. Cek ketersediaan dan kompatibilitas paket sebelum dipakai |
| Web frontend | React + TypeScript + Vite, Tailwind CSS, **shadcn/ui** | shadcn/ui dibangun di atas React dan Tailwind. Vite cukup karena backend sudah Flask, tidak perlu SSR |
| Data web | TanStack Query, TanStack Table, React Router, React Hook Form + Zod, Recharts | Fetch dan cache data, tabel, form tervalidasi, grafik (komponen chart shadcn memakai Recharts) |
| Backend | Python, Flask, Flask-SQLAlchemy, flask-smorest | ORM dan dokumentasi OpenAPI otomatis untuk klien Flutter dan React |
| Multi-database | `SQLALCHEMY_BINDS` Flask-SQLAlchemy (satu bind per database), inisialisasi tabel dengan `db.create_all()` | Satu model terikat ke satu database lewat `__bind_key__`; perubahan tabel yang sudah ada memakai SQL `ALTER TABLE` eksplisit |
| Auth | Flask-JWT-Extended, hashing password (argon2 atau bcrypt) | Access token pendek + refresh token |
| Penjadwalan | APScheduler | Sinkronisasi TPS ke MIS dan DSS, snapshot KPI harian, pengiriman ulang event |
| Database | MySQL 8 (InnoDB, utf8mb4), satu server dengan tujuh database dan satu user MySQL per database | Transaksi dan isolasi hak akses per sistem |
| Dev dan demo | XAMPP MySQL/MariaDB, Flask dijalankan lewat `python wsgi.py` | Backend membuat tujuh database/tabel yang belum ada dan seed data demo saat start |
| Pengujian | pytest (backend), widget test Flutter secukupnya | Fokus pada service dan aturan bisnis |

### 8.3 Modular monolith

**Prinsip:** satu aplikasi yang dideploy bersama, tetapi kode dipecah menjadi modul dengan batas jelas, sehingga bisa dipisah menjadi layanan terpisah suatu saat tanpa menulis ulang. Setiap modul dimiliki satu database sistem (lihat 9.1).

**Struktur setiap modul:**

```
modules/<nama>/
â”œâ”€â”€ __init__.py      # hanya mengekspor antarmuka publik (service)
â”œâ”€â”€ api.py           # Blueprint dan route (lapisan HTTP)
â”œâ”€â”€ schemas.py       # validasi request dan response
â”œâ”€â”€ models.py        # tabel milik modul ini (terikat ke satu database)
â”œâ”€â”€ services.py      # logika bisnis, pintu masuk satu-satunya bagi modul lain
â”œâ”€â”€ repository.py    # akses database
â”œâ”€â”€ events.py        # event yang diterbitkan dan ditangani
â””â”€â”€ jobs.py          # tugas terjadwal (sinkronisasi atau refresh), bila ada
```

**Daftar modul:**

| Modul | Sistem dan database | Tanggung jawab |
|---|---|---|
| `identity` | OAS (`geprek_oas`) | Login staf, user, role, izin, penugasan cakupan, audit log |
| `organization` | TPS (`geprek_tps`) | Area, cabang, gudang |
| `catalog` | TPS | Menu, kategori, harga, resep (BOM), bahan, atribut pedas |
| `customer` | TPS | Akun dan profil pelanggan |
| `sales` | TPS | Pesanan, pembayaran, tiket dapur, void |
| `inventory` | TPS | Saldo stok, mutasi, opname |
| `procurement` | TPS | Supplier resmi, harga kontrak, PO, usulan supplier |
| `distribution` | TPS | Permintaan stok, pengiriman, penerimaan barang |
| `workflow` | OAS | Mesin approval umum dan inbox persetujuan |
| `workforce` | OAS | Shift, absensi, cuti |
| `announcement` | OAS | Pengumuman dan notifikasi |
| `knowledge` | KMS (`geprek_kms`) | SOP, resep teks, FAQ, pelatihan |
| `reporting` | MIS (`geprek_mis`) | Sinkronisasi dari TPS, laporan, dan ekspor |
| `decision` | DSS (`geprek_dss`) | Rekomendasi pesanan, pemilihan supplier, rekomendasi menu, simulasi |
| `expert` | ES (`geprek_es`) | Basis aturan dan mesin inferensi |
| `executive` | EIS (`geprek_eis`) | KPI, snapshot, drill-down |

**Aturan dependensi:**

1. Modul hanya boleh memanggil modul lain lewat `services.py` (antarmuka publik), bukan mengimpor `models.py` atau `repository.py` milik modul lain.
2. Modul hanya menulis ke database milik sistemnya sendiri.
3. Modul analitik (`reporting`, `decision`, `expert`, `executive`) membaca data TPS hanya lewat antarmuka baca TPS yang memakai koneksi baca-saja, atau lewat salinan data di database sendiri hasil sinkronisasi.
4. Arah ketergantungan: `identity` dan `organization` dipakai semua; modul TPS tidak boleh bergantung pada `reporting`, `decision`, `expert`, atau `executive`.
5. Efek samping antar modul memakai **event in-process**. Dalam satu database, event berjalan sinkron di transaksi yang sama. Antar database, event dikirim lewat outbox (9.4).

**Event (contoh):**

| Event | Dari | Ke | Mekanisme |
|---|---|---|---|
| `OrderPaid` | `sales` (TPS) | `inventory` (TPS) | Sinkron, satu transaksi: kurangi stok sesuai BOM |
| `OrderVoided` | `sales` (TPS) | `inventory` (TPS) | Sinkron, satu transaksi: kembalikan stok |
| `GoodsReceived` | `distribution` (TPS) | `inventory`, `procurement` (TPS) | Sinkron, satu transaksi: tambah stok, catat selisih |
| `StockRequestSubmitted` | `distribution` (TPS) | `workflow` (OAS) | Outbox: buat permintaan approval |
| `VoidRequested` | `sales` (TPS) | `workflow` (OAS) | Outbox: buat permintaan approval |
| `ApprovalDecided` | `workflow` (OAS) | `distribution`, `procurement`, `sales` (TPS); `workforce` (OAS) | Outbox untuk TPS, sinkron untuk OAS: ubah status objek |
| `StockBelowMinimum` | `inventory` (TPS) | `announcement` (OAS) | Outbox: kirim notifikasi |

### 8.4 Struktur repositori

```
geprekjuara/
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ app/
â”‚   â”‚   â”œâ”€â”€ __init__.py        # create_app, registrasi modul
â”‚   â”‚   â”œâ”€â”€ core/              # config, db (binds), security, event_bus, outbox, errors, pagination
â”‚   â”‚   â””â”€â”€ modules/           # modul-modul di atas
â”‚   â”œâ”€â”€ wsgi.py                # bootstrap tabel/seed dan entry point development
â”‚   â”œâ”€â”€ seeds/                 # data demo per database
â”‚   â””â”€â”€ tests/
â”œâ”€â”€ web/
â”‚   â””â”€â”€ src/
â”‚       â”œâ”€â”€ components/ui/     # komponen shadcn
â”‚       â”œâ”€â”€ features/          # satu folder per modul backend
â”‚       â”œâ”€â”€ lib/               # api client, auth, util
â”‚       â””â”€â”€ routes/            # routing berbasis role
â”œâ”€â”€ mobile/
â”‚   â””â”€â”€ lib/
â”‚       â”œâ”€â”€ core/              # api client, auth, tema
â”‚       â””â”€â”€ features/          # auth, pos, orders, printing, menu_reco, announcements, shifts
â””â”€â”€ docs/                      # PRD ini dan dokumen pendukung
```

### 8.5 Keamanan dan akses

- Ada dua jenis akun yang dipisahkan: **staf** (tabel `users` di database OAS) dan **pelanggan** (tabel `customers` di database TPS). Endpoint login terpisah.
- Login dengan JWT: access token pendek, refresh token lebih panjang. Token berisi `actor_type` (`staff` atau `customer`), peran, dan cakupan, sehingga cek izin tidak perlu membaca database OAS di setiap request. Perubahan role berlaku setelah token diperbarui. Token di mobile disimpan di penyimpanan aman.
- Akun staf dibuat oleh Super Admin. Pelanggan mendaftar sendiri lewat endpoint publik terpisah dengan data minimal.
- Pengecekan di server, bukan hanya di antarmuka: dekorator izin (`@require("inventory.read")`) dan filter cakupan (`visible_branch_ids(user)`) di lapisan service.
- Hak akses database: tiap sistem punya user MySQL sendiri. Modul analitik memakai user baca-saja (`SELECT`) untuk membaca TPS.
- Audit log untuk aksi sensitif (approval, void, perubahan harga, perubahan role, penyesuaian stok), ditulis ke database OAS lewat event setelah transaksi sumber selesai.
- Praktik dasar: validasi semua input, query terparameter lewat ORM, pembatasan percobaan login, CORS dibatasi ke domain web, HTTPS di lingkungan produksi.

### 8.6 Konvensi API

- Awalan `/api/v1`, format JSON, nama field `snake_case`, dokumentasi OpenAPI otomatis dari flask-smorest.
- Daftar memakai paginasi (`page`, `per_page`) dan filter lewat query string.
- Format error seragam: `{ "error": { "code": "...", "message": "...", "details": [...] } }`.
- Pembuatan pesanan memakai `client_order_id` (UUID dari klien) agar pengiriman ulang akibat sinyal buruk tidak membuat pesanan ganda.
- Nominal uang disimpan sebagai bilangan bulat rupiah (`BIGINT`), jumlah barang sebagai `DECIMAL(12,3)`.

**Garis besar endpoint (contoh):**

| Modul | Endpoint | Role |
|---|---|---|
| identity | `POST /auth/staff/login`, `POST /auth/refresh` | Publik |
| customer | `POST /auth/customer/register`, `POST /auth/customer/login` | Publik |
| identity | `GET/POST /users`, `PUT /users/{id}/assignments` | Super Admin |
| catalog | `GET /branches/{id}/menus` | Publik dan staf |
| catalog | `POST/PUT /menus` | Admin Pusat |
| sales | `POST /orders`, `GET /orders/{id}`, `POST /orders/{id}/confirm`, `POST /orders/{id}/pay`, `POST /orders/{id}/status` | Kasir, Pelanggan (buat dan lihat milik sendiri) |
| sales | `GET /orders/{id}/kitchen-ticket` | Kasir |
| distribution | `POST /stock-requests`, `POST /delivery-orders`, `POST /goods-receipts` | Staf Gudang, Admin Gudang Pusat |
| procurement | `GET/POST /suppliers`, `POST /supplier-proposals`, `POST /purchase-orders` | Procurement, Store Manager |
| workflow | `GET /approvals/inbox`, `POST /approvals/{id}/decision` | Approver |
| workforce | `GET/POST /shifts`, `POST /attendance/check-in` | Store Manager, Kasir |
| knowledge | `GET /articles`, `POST /articles` | Semua (baca), Admin Pusat (tulis) |
| reporting | `GET /reports/sales`, `/reports/stock`, `/reports/exceptions`, `POST /reports/sync` | Manajer, Admin Pusat (sync) |
| decision | `POST /decision/order-recommendation`, `POST /decision/supplier-ranking`, `POST /decision/menu-recommendation` | Sesuai role |
| expert | `POST /expert/consult`, `GET/PUT /expert/rules` | Sesuai role, Admin Pusat |
| executive | `GET /executive/kpi`, `GET /executive/drilldown` | Owner, Area Manager |

### 8.7 Aplikasi web (React + shadcn/ui)

- Satu aplikasi web dengan **menu sidebar dan halaman berbeda per role**. Menu disusun dari izin user, tidak ditulis ulang untuk tiap role.
- Komponen utama shadcn: Sidebar, Data Table, Form, Dialog, Sheet, Tabs, Card, Badge, Chart, Toast.
- Pemilih cabang (dropdown) di bagian atas untuk Area Manager.
- Dashboard EIS memakai kartu KPI dan grafik tren. Drill-down lewat klik pada baris atau batang grafik.
- Halaman laporan dan dashboard menampilkan waktu sinkronisasi terakhir.
- Tampilan responsif agar Area Manager bisa membuka approval dari ponsel.

### 8.8 Aplikasi mobile (Flutter)

Satu proyek Flutter dengan **dua alur berdasarkan role** setelah login. Pemisahan menjadi dua aplikasi bisa dipertimbangkan sebagai pengembangan lanjutan.

| Alur | Layar utama |
|---|---|
| Kasir | Login, POS (pilih menu, keranjang, bayar), pesanan masuk, cetak tiket dan struk, riwayat shift hari ini, jadwal, pengumuman, absen, baca SOP dan FAQ |
| Pelanggan | Daftar dan login, pilih cabang, daftar menu, rekomendasi menu (D3), keranjang, kirim pesanan, status dan riwayat pesanan |

**Pencetakan:** tiket dapur dan struk dicetak lewat printer thermal ESC/POS. Bila printer tidak tersedia, aplikasi menampilkan pratinjau tiket di layar sehingga fitur tetap bisa didemokan.

### 8.9 Lingkungan dan deployment

- **Pengembangan:** XAMPP menjalankan MySQL/MariaDB lokal. `python wsgi.py` membuat database/tabel awal dan mengisi seed sebelum menjalankan Flask. Web dijalankan lewat dev server Vite; Flutter terhubung ke alamat jaringan lokal.
- **Demo:** backend Flask dan MySQL lokal tetap berjalan; web memakai dev server Vite dan mobile memakai `--dart-define=API_BASE_URL`.
- Seed berjalan otomatis saat `python wsgi.py`; `flask sync all` menjalankan sinkronisasi ke MIS, DSS, dan EIS.

## 9. Arsitektur dan model data

### 9.1 Pembagian database

Tujuh database berada di satu server MySQL. Setiap database dimiliki satu sistem dan hanya ditulis oleh modul sistem tersebut.

| Database | Sistem | Modul pemilik | Isi tabel | Sifat data |
|---|---|---|---|---|
| `geprek_tps` | TPS | `organization`, `catalog`, `customer`, `sales`, `inventory`, `procurement`, `distribution` | Wilayah, menu dan resep, pelanggan, pesanan, pembayaran, stok, supplier, permintaan stok, pengiriman, penerimaan barang | Transaksional dan data induk |
| `geprek_oas` | OAS | `identity`, `workflow`, `workforce`, `announcement` | Akun staf, role, izin, penugasan, audit log, approval, shift, absensi, cuti, pengumuman, notifikasi | Administrasi dan alur kerja |
| `geprek_kms` | KMS | `knowledge` | Artikel SOP, resep, FAQ, versi artikel, modul pelatihan, tag | Konten pengetahuan |
| `geprek_mis` | MIS | `reporting` | Tabel fakta dan dimensi hasil sinkronisasi dari TPS, catatan sinkronisasi | Salinan analitik (tabel laporan) |
| `geprek_dss` | DSS | `decision` | Parameter, fitur menu, hasil prakiraan, evaluasi supplier, simulasi, analisis menu, log rekomendasi | Hasil analisis dan parameter |
| `geprek_es` | ES | `expert` | Aturan, definisi fakta, sesi konsultasi, hasil inferensi | Basis pengetahuan pakar |
| `geprek_eis` | EIS | `executive` | Snapshot KPI, target, peringatan | Ringkasan eksekutif |

**Penempatan tabel fondasi.** Akun staf, role, dan penugasan ditempatkan di OAS karena merupakan bagian administrasi kantor. Data wilayah (area, cabang, gudang) ditempatkan di TPS karena merupakan data induk tempat transaksi terjadi. Akun pelanggan ada di TPS karena pelanggan hanya relevan bagi transaksi. Alternatif (database kedelapan untuk data bersama) dicatat di bagian 14.

### 9.2 Aturan antar database

1. **Tidak ada foreign key lintas database.** Secara teknis hal ini bisa dilakukan pada satu server MySQL, tetapi tidak dipakai agar tiap database tetap independen.
2. **Tidak ada JOIN lintas database di SQL.** Data dari sistem lain diambil lewat antarmuka baca (service) atau lewat salinan di database sendiri.
3. **Referensi logis.** Kolom seperti `branch_id`, `user_id`, atau `menu_id` yang menunjuk ke database lain hanya bertipe `BIGINT` tanpa foreign key. Validasi keberadaannya dilakukan di lapisan service.
4. **Salinan untuk tampilan.** Data yang perlu ditampilkan tanpa mengambil dari sistem lain disalin saat dibuat (contoh: `approvals.summary` berisi ringkasan objek, tabel dimensi di MIS berisi nama cabang dan menu).
5. **Satu penulis per database.** Hanya modul pemilik yang menulis. Modul lain meminta lewat service atau event.
6. **Transaksi hanya atomik dalam satu database.** Proses yang melibatkan lebih dari satu database memakai event dengan outbox (9.4).

### 9.3 Sinkronisasi data antar sistem

```
TPS â”€â”€(ETL terjadwal)â”€â”€â–º MIS â”€â”€â”
 â”‚                              â”œâ”€â”€â–º EIS (snapshot KPI)
 â”œâ”€â”€(refresh fitur)â”€â”€â”€â”€â–º DSS â”€â”€â”€â”˜
 â”œâ”€â”€(baca saat konsultasi)â–º ES
 â””â—„â”€â”€(event + outbox)â”€â”€â–º OAS (approval, notifikasi)
KMS berdiri sendiri (ES dan OAS hanya menyimpan id artikel sebagai referensi logis)
```

| Aliran | Mekanisme | Frekuensi (bisa diatur) | Dipakai oleh |
|---|---|---|---|
| TPS â†’ MIS | ETL inkremental memakai penanda terakhir (`updated_at` atau id) dari tabel TPS ke tabel fakta dan dimensi MIS | Tiap 15 menit dan tombol sinkron manual | M1-M7 |
| TPS â†’ DSS | Refresh `menu_features` (penjualan 30 hari, popularitas, margin) dan data masukan prakiraan | Harian dan saat diminta | D1, D3, D5 |
| TPS + MIS â†’ EIS | Penyusunan `kpi_snapshots` per hari untuk level pusat, area, dan cabang | Harian dan refresh manual | I1-I6 |
| TPS â†’ ES | Fakta (stok, penjualan) dibaca lewat antarmuka baca saat konsultasi, aturan dibaca dari database ES | Saat diminta | E1-E4 |
| TPS â†” OAS | Event dengan outbox | Hampir real-time | Approval, notifikasi |

Setiap job ETL mencatat hasilnya di `etl_runs` (MIS) atau tabel pencatat serupa di database tujuan: nama job, penanda terakhir, status, jumlah baris, waktu mulai dan selesai.

### 9.4 Konsistensi lintas database

Transaksi database hanya menjamin atomik di dalam satu database. Untuk proses lintas database dipakai **outbox**:

1. Saat modul menulis datanya, ia juga menulis satu baris `outbox_events` di database yang sama dan dalam transaksi yang sama.
2. Setelah transaksi selesai, pengirim event mencoba mengantarkannya ke penerima. Penyapu terjadwal (APScheduler, tiap menit) mengulang event yang belum terkirim.
3. Penerima memproses event secara **idempotent**: id event dicatat di `processed_events`, sehingga event yang datang dua kali tidak diproses dua kali.

| Proses | Database terlibat | Pendekatan |
|---|---|---|
| Pesanan dibayar, stok berkurang | TPS saja | Satu transaksi |
| Penerimaan barang, stok bertambah, selisih tercatat | TPS saja | Satu transaksi |
| Permintaan stok â†’ approval | TPS â†’ OAS | Outbox. Status permintaan `menunggu_approval` sampai keputusan kembali |
| Keputusan approval â†’ status objek | OAS â†’ TPS | Outbox. Handler idempotent, diulang bila gagal |
| Void: permintaan, approval, pengembalian stok | TPS â†’ OAS â†’ TPS | Outbox dua arah |
| Pengajuan cuti dan keputusannya | OAS saja | Satu transaksi |
| Audit log aksi sensitif | TPS â†’ OAS | Event setelah transaksi sumber selesai |

Sistem tidak memakai two-phase commit (XA) antar database, agar sederhana. Konsekuensinya, ada jeda singkat antara perubahan di satu database dan dampaknya di database lain, dan status perantara (seperti `menunggu_approval`) harus ditangani di antarmuka.

### 9.5 Hubungan utama per database

**TPS**

```mermaid
erDiagram
    AREAS ||--o{ BRANCHES : memiliki
    BRANCHES ||--o{ WAREHOUSES : "punya gudang"
    CUSTOMERS ||--o{ ORDERS : membuat
    BRANCHES ||--o{ ORDERS : menerima
    ORDERS ||--|{ ORDER_ITEMS : berisi
    MENUS ||--o{ ORDER_ITEMS : dipesan
    MENUS ||--o{ MENU_INGREDIENTS : "resep (BOM)"
    ITEMS ||--o{ MENU_INGREDIENTS : bahan
    WAREHOUSES ||--o{ STOCK_BALANCES : menyimpan
    ITEMS ||--o{ STOCK_BALANCES : stok
    BRANCHES ||--o{ STOCK_REQUESTS : mengajukan
    STOCK_REQUESTS ||--|{ STOCK_REQUEST_ITEMS : berisi
    STOCK_REQUESTS ||--o| DELIVERY_ORDERS : dipenuhi
    SUPPLIERS ||--o{ PURCHASE_ORDERS : menerima
```

**OAS**

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : memiliki
    ROLES ||--o{ USER_ROLES : dipakai
    ROLES ||--o{ ROLE_PERMISSIONS : mengizinkan
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : dimiliki
    USERS ||--o{ USER_ASSIGNMENTS : ditugaskan
    USERS ||--o{ SHIFTS : dijadwalkan
    USERS ||--o{ ATTENDANCES : absen
    USERS ||--o{ LEAVE_REQUESTS : mengajukan
    APPROVALS }o--|| APPROVAL_RULES : "diatur oleh"
    ANNOUNCEMENTS ||--o{ NOTIFICATIONS : memicu
```

Relasi ke database lain (misalnya `shifts.branch_id` ke cabang di TPS) adalah referensi logis, tidak digambar sebagai relasi.

### 9.6 Kolom penting per database

#### `geprek_tps`

| Tabel | Kolom penting |
|---|---|
| `areas`, `branches` | `id`, `name`, `city`, `address`, `area_id` (di `branches`), `is_active` |
| `warehouses` | `id`, `type` (`pusat` atau `cabang`), `branch_id` (kosong untuk pusat) |
| `menu_categories`, `menus` | `id`, `category_id`, `name`, `price`, `spice_level` (0-5), `is_active` |
| `menu_branch_availability` | `menu_id`, `branch_id`, `is_available` |
| `items` | `id`, `name`, `unit`, `type` (`kering` atau `segar`), `standard_cost`, `min_stock`, `shelf_life_days` |
| `menu_ingredients` | `menu_id`, `item_id`, `qty` |
| `customers` | `id`, `name`, `email`, `phone`, `password_hash`, `is_active` |
| `orders` | `id`, `client_order_id`, `branch_id`, `customer_id` (kosong untuk penjualan kasir), `channel` (`pos` atau `app`), `order_type` (`dine_in` atau `take_away`), `status`, `payment_status`, `total`, `created_by` (id staf, referensi logis) |
| `order_items` | `order_id`, `menu_id`, `qty`, `unit_price` |
| `payments` | `order_id`, `method` (`cash` atau `qris`), `amount`, `paid_at`, `recorded_by` |
| `voids` | `id`, `order_id`, `reason`, `status`, `requested_by` |
| `expenses` | `id`, `branch_id`, `category`, `amount`, `spent_at`, `recorded_by` |
| `stock_balances` | `warehouse_id`, `item_id`, `qty`, `updated_at` |
| `stock_movements` | `warehouse_id`, `item_id`, `qty` (+/-), `reason`, `ref_type`, `ref_id`, `created_at` (hanya ditambah, tidak diubah) |
| `stock_opnames` | `id`, `warehouse_id`, `item_id`, `system_qty`, `counted_qty`, `counted_by`, `counted_at` |
| `suppliers` | `id`, `name`, `contact`, `status` (`proposed`, `approved`, `rejected`) |
| `supplier_branch`, `supplier_prices` | `supplier_id`, `branch_id` atau `item_id`, `price`, `valid_from`, `valid_to` |
| `supplier_proposals` | `id`, `supplier_id`, `proposed_by`, `price_offer`, `reason`, `status` |
| `purchase_orders`, `purchase_order_items` | `id`, `supplier_id`, `destination_warehouse_id`, `status`, `item_id`, `qty`, `price` |
| `stock_requests`, `stock_request_items` | `id`, `branch_id`, `status`, `total_estimate`, `requested_by`, `item_id`, `qty` |
| `delivery_orders`, `delivery_order_items` | `id`, `stock_request_id`, `from_warehouse_id`, `status`, `item_id`, `qty` |
| `goods_receipts`, `goods_receipt_items` | `id`, `source_type`, `source_id`, `warehouse_id`, `received_at`, `item_id`, `qty_expected`, `qty_received`, `condition` |
| `outbox_events`, `processed_events` | `id`, `type`, `payload` (JSON), `status`, `attempts`, `created_at`, `processed_at` |

Catatan: stok dihitung dari `stock_movements` dan disimpan sebagai saldo di `stock_balances` agar cepat dibaca. Seluruh perubahan stok harus lewat modul `inventory`.

#### `geprek_oas`

| Tabel | Kolom penting |
|---|---|
| `users` | `id`, `name`, `email`, `password_hash`, `is_active` |
| `roles`, `permissions`, `role_permissions`, `user_roles` | Daftar role, izin (misalnya `inventory.read`), dan pemetaannya |
| `user_assignments` | `user_id`, `scope_type`, `scope_id` (id area, cabang, atau gudang di TPS, referensi logis) |
| `audit_logs` | `id`, `actor_id`, `action`, `ref_type`, `ref_id`, `detail` (JSON), `created_at` |
| `approvals` | `id`, `ref_type`, `ref_id`, `branch_id`, `summary` (JSON), `level`, `approver_role`, `status`, `decided_by`, `decided_at`, `note` |
| `approval_rules` | `ref_type`, `threshold_amount`, `escalate_to_role` |
| `shifts`, `attendances`, `leave_requests` | `user_id`, `branch_id`, jadwal atau waktu absen, status cuti |
| `announcements`, `notifications` | `id`, `scope_type`, `scope_id`, `title`, `body`, `target_user_id`, `read_at` |
| `outbox_events`, `processed_events` | Sama seperti di TPS |

#### `geprek_kms`

| Tabel | Kolom penting |
|---|---|
| `knowledge_articles` | `id`, `type` (`sop`, `resep`, `faq`), `title`, `body`, `current_version`, `status` |
| `article_versions` | `article_id`, `version`, `body`, `changed_by`, `changed_at` |
| `training_modules`, `training_questions` | Materi dan soal kuis |
| `training_progress` | `user_id` (referensi logis), `module_id`, `score`, `completed_at` |
| `tags`, `article_tags` | Kategori dan pemetaan |

#### `geprek_mis`

| Tabel | Kolom penting |
|---|---|
| `dim_branch`, `dim_menu`, `dim_item`, `dim_supplier` | Salinan atribut dari TPS (nama, kota, area, kategori, level pedas) untuk laporan tanpa JOIN lintas database |
| `fact_sales_daily` | `date`, `branch_id`, `menu_id`, `qty`, `revenue`, `orders_count` |
| `fact_stock_daily` | `date`, `branch_id`, `item_id`, `opening_qty`, `closing_qty`, `used_qty`, `adjustment_qty` |
| `fact_expense_daily` | `date`, `branch_id`, `amount` |
| `fact_supplier_delivery` | `date`, `supplier_id`, `branch_id`, `qty_expected`, `qty_received`, `on_time` |
| `fact_exceptions` | `date`, `branch_id`, `type`, `severity`, `detail` (JSON) |
| `etl_runs` | `job`, `watermark`, `status`, `rows`, `started_at`, `finished_at` |

#### `geprek_dss`

| Tabel | Kolom penting |
|---|---|
| `decision_params` | `key`, `value`, `scope` (misalnya jumlah hari rata-rata, persentase stok pengaman) |
| `menu_features` | `menu_id`, `branch_id`, `qty_30d`, `popularity_rank`, `avg_price`, `margin_pct`, `updated_at` |
| `forecast_results` | `branch_id`, `item_id`, `window_days`, `forecast_qty`, `safety_qty`, `recommended_qty`, `created_at` |
| `supplier_criteria` | `criterion`, `type` (`benefit` atau `cost`), `weight` |
| `supplier_evaluations` | `supplier_id`, `item_id`, `scores` (JSON), `total_score`, `evaluated_at` |
| `price_simulations` | `menu_id`, `scenario` (JSON), `result` (JSON), `created_by`, `created_at` |
| `menu_analysis` | `menu_id`, `period`, `popularity`, `margin`, `quadrant` |
| `menu_recommendation_logs` | `id`, `customer_id` (kosong bila tidak perlu), `branch_id`, `input` (JSON), `result` (JSON), `created_at` |

#### `geprek_es`

| Tabel | Kolom penting |
|---|---|
| `es_facts` | `code`, `label`, `data_type`, `source` (asal fakta, misalnya stok TPS atau input pengguna) |
| `es_rules` | `id`, `category`, `conditions` (JSON), `conclusion`, `explanation`, `priority`, `is_active`, `source_article_id` (referensi logis ke KMS) |
| `es_sessions` | `id`, `user_id`, `branch_id`, `category`, `input_facts` (JSON), `created_at` |
| `es_results` | `session_id`, `rule_id`, `conclusion`, `explanation` |

#### `geprek_eis`

| Tabel | Kolom penting |
|---|---|
| `kpi_snapshots` | `date`, `scope_type`, `scope_id`, `revenue`, `food_cost`, `opex`, `profit`, `orders_count`, `aov` |
| `kpi_targets` | `scope_type`, `scope_id`, `metric`, `period`, `target_value` |
| `eis_alerts` | `id`, `scope_type`, `scope_id`, `metric`, `severity`, `message`, `created_at`, `acknowledged_by` |

## 10. Kebutuhan non-fungsional

| Aspek | Target |
|---|---|
| Keamanan | Cek izin dan cakupan di server, password ter-hash, user MySQL terpisah per database, audit log untuk aksi sensitif |
| Konsistensi data | Dalam satu database: transaksi atomik (pengurangan stok, pembayaran, penerimaan barang). Lintas database: outbox dan event idempotent. Tidak boleh ada stok negatif tanpa tercatat |
| Kesegaran data | MIS tertinggal dari TPS paling lama satu siklus sinkronisasi (default 15 menit). EIS dan DSS diperbarui harian dan bisa dipicu manual. Waktu sinkronisasi terakhir selalu ditampilkan |
| Kinerja | Operasi POS dan daftar menu terasa cepat (target respons sekitar setengah detik pada data demo). Laporan dan dashboard tidak membebani TPS karena membaca database MIS dan EIS |
| Keandalan | Pesanan tidak ganda berkat `client_order_id`. Event yang gagal diulang otomatis. Aplikasi mobile menampilkan pesan jelas bila koneksi gagal. Mode offline tidak didukung |
| Kegunaan | Antarmuka bahasa Indonesia, konsisten memakai shadcn/ui, kasir bisa membuat pesanan dalam beberapa ketukan, status perantara (seperti menunggu approval) ditampilkan jelas |
| Pemeliharaan | Batas modul dan database ditaati, inisialisasi awal idempoten dengan SQLAlchemy `create_all()`, perubahan skema eksplisit, pengujian untuk service inti (stok, approval, outbox, rekomendasi) |
| Privasi | Data pelanggan minimal (nama dan kontak), pelanggan hanya bisa melihat data miliknya |

## 11. Data demo

Demo butuh data yang cukup agar MIS, DSS, dan EIS terlihat bermakna. Seed di `backend/seeds/` dijalankan otomatis saat `python wsgi.py`:

- **TPS:** 2-3 area, 6-10 cabang, satu gudang pusat, 15-25 menu dengan level pedas dan resep (BOM), 20-30 bahan, 4-6 supplier, dan riwayat penjualan 60-90 hari acak realistis (pola akhir pekan dan jam ramai). Beberapa permintaan stok dengan status berbeda, serta beberapa kondisi sengaja dibuat (stok di bawah minimum, barang hampir kedaluwarsa) untuk memicu aturan ES.
- **OAS:** akun contoh untuk setiap role staf, role dan izin, penugasan cakupan, aturan approval, contoh shift dan pengumuman.
- **KMS:** contoh SOP, resep, FAQ, dan satu modul pelatihan.
- **ES:** aturan contoh (R1-R3 dan beberapa lainnya) dan definisi fakta.
- **DSS:** parameter default dan bobot kriteria supplier.

Setelah seed, jalankan `flask sync all` sekali untuk mengisi MIS, DSS (fitur menu), dan EIS (snapshot KPI) dari data TPS.

## 12. Rencana pengerjaan

Tanpa tenggat tertentu. Urutan disusun agar setiap fase menghasilkan sesuatu yang bisa didemokan.

> Rincian Fase 0 ada di [PRD Setup Awal Proyek](PRD-00-setup-awal-proyek.md).

| Fase | Isi | Hasil yang bisa didemokan |
|---|---|---|
| 0. Fondasi | Repositori, tujuh database XAMPP, koneksi multi-bind, inisialisasi tabel SQLAlchemy, event bus dan outbox, `identity` (OAS) dan `organization` (TPS), login, RBAC + cakupan, seed awal, kerangka web dan mobile | Login semua role, menu sidebar sesuai role, event uji coba antar database |
| 1. TPS inti | `catalog`, `customer`, `sales`, `inventory`; POS kasir, cetak tiket, pesanan pelanggan (T1-T5) | Alur pesanan dari pelanggan sampai tiket tercetak dan stok berkurang |
| 2. Rantai pasok dan approval | `distribution`, `procurement`, `workflow`; T6-T8, O3 | Permintaan stok di TPS â†’ approval di OAS â†’ pengiriman â†’ penerimaan |
| 3. OAS dan KMS | `announcement`, `workforce`, `knowledge`; O1, O2, K1-K3 | Pengumuman, jadwal shift, SOP |
| 4. MIS dan EIS | `reporting` (ETL ke MIS), `executive` (snapshot KPI); M1-M3, I1-I2 | Laporan dan dashboard dengan drill-down, waktu sinkronisasi terlihat |
| 5. DSS dan ES | `decision` (refresh fitur), `expert`; D1-D3, E1-E2 | Rekomendasi menu, pesanan bahan, supplier, saran stok kritis |
| 6. Pelengkap | Semua fitur P2 lalu P3 sesuai waktu | Fitur tambahan |
| 7. Penyelesaian | Pengujian, perbaikan, data demo final, laporan dan presentasi | Siap dikumpulkan |

## 13. Skenario demo dan kriteria penerimaan

Skenario yang menunjukkan ketujuh sistem dalam satu cerita:

1. **DSS:** pelanggan membuka aplikasi, memasukkan anggaran dan toleransi pedas, lalu mendapat tiga paket rekomendasi, dan memesan salah satunya.
2. **TPS:** kasir menerima pesanan, mengonfirmasi, mencatat pembayaran, tiket dapur tercetak. Stok bahan berkurang otomatis.
3. **MIS:** setelah sinkronisasi, Store Manager melihat laporan penjualan hari itu. Laporan pengecualian menandai stok ayam di bawah minimum.
4. **ES:** sistem menyarankan tindakan untuk stok kritis dan menjelaskan alasannya.
5. **DSS dan TPS:** Staf Gudang membuat permintaan stok dengan jumlah saran D1.
6. **OAS:** permintaan masuk ke inbox Store Manager, lalu Area Manager (karena nilainya melewati batas), lalu disetujui. Status permintaan di TPS berubah.
7. **TPS:** Admin Gudang Pusat mengirim, Staf Gudang cabang melakukan penerimaan, stok bertambah.
8. **KMS:** staf membuka SOP atau FAQ terkait.
9. **EIS:** Owner melihat dashboard KPI dan menelusuri dari total pusat sampai satu cabang.

**Kriteria penerimaan umum:**

- Setiap role hanya melihat data dalam cakupannya (diuji dengan dua cabang berbeda).
- Tidak ada foreign key atau JOIN lintas database di skema maupun kueri.
- Pesanan yang dikirim dua kali dengan `client_order_id` sama hanya menjadi satu pesanan.
- Pembayaran pesanan mengurangi stok sesuai resep dalam satu transaksi, dan void yang disetujui mengembalikannya.
- Permintaan stok di TPS muncul di inbox OAS dan keputusannya kembali ke TPS. Event yang terkirim dua kali tidak membuat approval ganda.
- Approval berjenjang mengikuti aturan di `approval_rules`.
- Rekomendasi menu tidak melebihi anggaran dan tidak memuat menu yang tidak tersedia atau terlalu pedas.
- Setelah sinkronisasi, angka penjualan di MIS dan EIS cocok dengan data TPS untuk periode yang sama.

## 14. Asumsi, risiko, dan keputusan terbuka

### Asumsi

1. **"Users" yang memakai aplikasi mobile adalah pelanggan** yang memesan dan memakai rekomendasi menu. Bila yang dimaksud berbeda, bagian role, T4-T5, dan D3 perlu disesuaikan.
2. Pelanggan hanya makan di tempat atau bawa pulang, tanpa pengantaran.
3. Pembayaran dicatat kasir (tunai atau QRIS manual), tidak ada integrasi pembayaran online.
4. Satu proyek Flutter dengan dua alur berdasarkan role.
5. Staf Gudang Cabang memakai web (komputer atau tablet), bukan aplikasi mobile.
6. Frontend web memakai React + Vite + TypeScript karena shadcn/ui berbasis React.
7. Tujuh database berada di satu server MySQL (bukan tujuh server).
8. Akun staf dan role di database OAS, data wilayah dan akun pelanggan di database TPS.
9. Nilai ambang approval, bobot SAW, aturan ES, dan frekuensi sinkronisasi adalah contoh dan bisa diubah.

### Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Lingkup terlalu besar untuk waktu yang ada | Fitur tidak selesai | Kerjakan per fase, hanya P1 yang wajib |
| Proses lintas database tidak konsisten (event hilang atau ganda) | Status approval tidak sinkron dengan objek | Outbox, handler idempotent, penyapu pengiriman ulang, uji khusus |
| Data MIS, DSS, EIS tertinggal dari TPS | Laporan tampak berbeda dari kenyataan | Tampilkan waktu sinkronisasi, tombol sinkron manual, hitung ulang saat demo |
| Migrasi dan konfigurasi tujuh database rumit | Waktu terbuang di infrastruktur | Selesaikan di fase 0, skrip init dan seed otomatis |
| Integrasi printer thermal bermasalah | Demo cetak tiket gagal | Sediakan pratinjau tiket di layar sebagai cadangan |
| Data demo sedikit | MIS, DSS, EIS terlihat kosong | Skrip seed riwayat 60-90 hari |
| Batas modul bocor seiring waktu | Monolith berantakan | Aturan dependensi di 8.3 dan 9.2, tinjau impor antar modul |
| Rumit mengatur cakupan data | Kebocoran data antar cabang | Satu helper cakupan di lapisan service dan uji dengan dua cabang |

### Keputusan terbuka

1. Jumlah anggota tim dan tenggat, untuk menyesuaikan fase 6.
2. Apakah printer thermal tersedia untuk demo.
3. Kriteria penilaian dosen, agar fitur bisa diprioritaskan sesuai rubrik.
4. Penempatan tabel fondasi: saat ini akun staf di OAS dan wilayah di TPS. Alternatifnya satu database kedelapan (misalnya `geprek_core`) untuk data bersama. Itu lebih bersih secara arsitektur, tetapi menambah jumlah database di luar tujuh sistem.
5. Frekuensi sinkronisasi MIS (default 15 menit) dan apakah perlu mendekati real-time.

