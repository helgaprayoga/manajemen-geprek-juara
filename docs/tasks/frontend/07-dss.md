# Frontend — DSS (Decision Support System)

Sistem hanya menghitung dan merekomendasikan; manusia tetap memutuskan.

> Acuan UI: [design-system.md](design-system.md) · Referensi visual: [`../../mockup-dashboard.html`](../../mockup-dashboard.html).

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| FE-DSS-01 | Rekomendasi jumlah pesanan bahan: atur parameter, lihat saran per bahan, ubah sebelum diajukan | D1 | P1 | FE-FND-06 | Saran tampil per bahan; nilai bisa diedit lalu dikirim ke form permintaan stok |
| FE-DSS-02 | Pemilihan supplier (SAW): atur bobot, lihat ranking + rincian skor | D2 | P1 | FE-FND-06 | Bobot bisa diubah; ranking dan skor per kriteria tampil |
| FE-DSS-03 | Rekomendasi menu pelanggan (mobile): input, 3 paket, alasan, "Pesan paket ini" | D3 | P1 | FE-PLG-02 | Paket tidak melebihi anggaran, hanya menu tersedia, pedas ≤ toleransi; tombol mengisi keranjang |
| FE-DSS-04 | Simulasi what-if harga: ubah harga/diskon, lihat estimasi pendapatan & margin | D4 | P2 | FE-FND-06 | Asumsi bisa diatur; hasil estimasi berubah sesuai input |
| FE-DSS-05 | Analisis menu: 4 kuadran popularitas × margin | D5 | P2 | FE-FND-06 | Scatter/kuadran tampil dengan label menu |
| FE-DSS-06 | Panel parameter DSS: `decision_params`, bobot kriteria supplier | D1, D2 | P1 | FE-FND-06 | Perubahan parameter tersimpan dan dipakai perhitungan berikutnya |

## Catatan teknis

- **D3 (rekomendasi menu):** input cabang, anggaran, jumlah orang, toleransi pedas (0–5), kategori, prioritas (hemat/porsi/favorit).
- Output D3: tiga paket berisi daftar menu, total harga, sisa anggaran, dan alasan singkat.
- Kasus khusus D3: tidak ada paket yang cocok → tampilkan opsi terdekat dan saran menaikkan anggaran; cabang baru → popularitas netral.
- Ketersediaan menu saat rekomendasi dicek ke TPS; tampilkan pesan bila menu habis.
- Tampilkan penjelasan singkat "kenapa saran ini muncul" untuk D1/D2/D3.

## Perintah Arsitektur Modular Monolith

- Seluruh layar rekomendasi dan simulasi berada di feature module `decision`.
- DSS membaca data TPS hanya melalui read contract/API yang disediakan; jangan mengimpor model atau repository `sales`, `inventory`, atau `catalog`.
- Form input, ranking, alasan rekomendasi, dan fallback tidak ada paket yang cocok harus menjadi state/adapter milik `decision`.
- Tombol rekomendasi pada mobile/web hanya menavigasi ke feature `decision`; hasil tidak boleh mengubah transaksi tanpa melalui kontrak modul sumber.
