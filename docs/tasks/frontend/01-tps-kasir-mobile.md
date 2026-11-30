# Frontend — TPS Kasir (Mobile)

Aplikasi Flutter untuk **Kasir**. Mencakup POS, cetak tiket/struk, pesanan pelanggan masuk, void, shift, dan absensi.

> Token warna/tipografi mengikuti [design-system.md](design-system.md); komponen mobile mengikuti FE-FND-12.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-KSR-01 | Layout POS + katalog menu (kategori, pencarian, ketersediaan cabang) | T1 | P1 | FE-FND-11, FE-FND-12 | Menu tampil sesuai cabang kasir; pencarian dan filter kategori bekerja |
| FE-KSR-02 | Keranjang + ubah jumlah + pilih `dine_in`/`take_away` + total | T1 | P1 | FE-KSR-01 | Total dan jumlah item benar; tipe pesanan tersimpan di keranjang |
| FE-KSR-03 | Pembayaran tunai atau QRIS (dicatat manual) | T1 | P1 | FE-KSR-02 | Kasir mencatat metode dan nominal; tombol bayar mengirim pesanan |
| FE-KSR-04 | Tiket dapur & struk: pratinjau layar + cetak ESC/POS | T2 | P1 | FE-KSR-03, FE-FND-12 | Tiket dan struk tampil; bila printer tidak ada, pratinjau tetap bisa didemokan |
| FE-KSR-05 | Daftar pesanan pelanggan masuk + konfirmasi atau tolak | T3 | P1 | FE-FND-11 | Pesanan `pending` muncul real-time/polling; tolak meminta alasan |
| FE-KSR-06 | Ubah status pesanan `confirmed` → `ready` → `completed` | T3 | P1 | FE-KSR-05 | Status berubah dan tercermin di aplikasi pelanggan |
| FE-KSR-07 | Ajukan void/refund + lihat status approval | T11 | P3 | FE-KSR-06 | Form alasan terkirim; status menunggu/disetujui/ditolak tampil |
| FE-KSR-08 | Lihat jadwal shift + pengumuman + notifikasi | O1, O2 | P1 | FE-FND-11 | Jadwal dan pengumuman milik kasir tampil; notifikasi bisa ditandai dibaca |
| FE-KSR-09 | Absensi masuk/pulang + ajukan cuti | O4 | P2 | FE-FND-11 | Check-in/out tercatat dengan waktu; pengajuan cuti punya status |
| FE-KSR-10 | Riwayat shift/transaksi hari ini | T1 | P2 | FE-KSR-03 | Daftar transaksi hari ini akurat sesuai cabang kasir |
| FE-KSR-11 | Polling status pesanan pelanggan | T3 | P1 | FE-KSR-05 | Daftar pesanan diperbarui berkala tanpa menekan refresh manual |
| FE-KSR-12 | Baca SOP/FAQ dari KMS di mobile | K1, K3 | P2 | FE-FND-11 | Artikel SOP/FAQ bisa dibaca dari aplikasi kasir |

## Catatan teknis

- Gunakan `client_order_id` (UUID) saat membuat pesanan agar kirim ulang tidak menggandakan pesanan.
- Cetak memakai paket ESC/POS (mis. `esc_pos_utils_plus`) ke printer thermal Bluetooth; sediakan fallback pratinjau.
- Stok berkurang otomatis di backend saat pembayaran tercatat — aplikasi kasir cukup menampilkan hasil.
- Jangan tampilkan data cabang lain; scope mengikuti token kasir.

## Perintah Arsitektur Modular Monolith

- Modul utama task ini adalah `sales`, `inventory`, `workflow`, `workforce`, `announcement`, dan `knowledge`; implementasi web/mobile ditempatkan pada folder feature modul masing-masing.
- POS dan pesanan hanya memanggil kontrak API `sales`; stok, approval, shift, pengumuman, dan SOP diakses melalui adapter modul terkait, bukan melalui state internal modul lain.
- Komponen keranjang, status, polling, dan printer yang dipakai ulang masuk ke `features/_shared/`; aturan kasir tetap berada di feature `sales`.
- Setiap aksi harus membawa permission dan branch scope dari token; mock adapter wajib mengembalikan bentuk data yang sama dengan API produksi.
