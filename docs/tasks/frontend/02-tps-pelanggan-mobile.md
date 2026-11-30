# Frontend — TPS Pelanggan (Mobile)

Aplikasi Flutter untuk **Pelanggan**: pilih cabang, pesan, lacak status, dan riwayat.

> Token warna/tipografi mengikuti [design-system.md](design-system.md); komponen mobile mengikuti FE-FND-12.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-PLG-01 | Daftar & login pelanggan (data minimal) | T4 | P1 | FE-FND-11 | Registrasi dan login berhasil; token pelanggan tersimpan aman |
| FE-PLG-02 | Pilih cabang + daftar menu publik dengan ketersediaan | T4 | P1 | FE-PLG-01 | Hanya menu yang tersedia di cabang terpilih yang bisa dipesan |
| FE-PLG-03 | Keranjang + tipe pesanan + kirim pesanan | T4 | P1 | FE-PLG-02 | Pesanan terkirim dengan status `pending`; kirim ulang tidak menggandakan |
| FE-PLG-04 | Status pesanan (polling) + riwayat pesanan | T5 | P1 | FE-PLG-03 | Status mengikuti perubahan dari kasir; riwayat menampilkan pesanan sendiri |
| FE-PLG-05 | Profil pelanggan + logout | T5 | P2 | FE-PLG-01 | Profil menampilkan data minimal; logout membersihkan sesi |
| FE-PLG-06 | Slot layar rekomendasi menu (isi di FE-DSS-03) | D3 | P1 | FE-PLG-02 | Tombol masuk ke layar rekomendasi tersedia dari menu/keranjang |

## Catatan teknis

- Pelanggan hanya melihat menu publik per cabang dan data pesanan miliknya.
- Pembayaran tidak dilakukan di aplikasi pelanggan; kasir mencatat saat konfirmasi.
- Tampilkan estimasi status dengan label jelas (`Menunggu`, `Dikonfirmasi`, `Siap`, `Selesai`, `Dibatalkan`).
- Mode offline tidak didukung; tampilkan pesan koneksi yang jelas.

## Perintah Arsitektur Modular Monolith

- Modul utama task ini adalah `customer`, `organization`, `catalog`, `sales`, dan `decision`; halaman pelanggan ditempatkan pada feature module tersebut, bukan di shell kasir.
- Pilih cabang dan menu melalui kontrak publik `organization`/`catalog`; pembuatan serta pelacakan pesanan hanya melalui kontrak `sales`.
- Rekomendasi hanya membaca kontrak publik `decision`; jangan mengimpor model atau state internal TPS dari modul lain.
- Keranjang, polling, dan status UI boleh memakai komponen bersama, tetapi data pelanggan harus difilter berdasarkan identitas dan branch scope dari token.
