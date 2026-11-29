# Backend — Expert (ES)

Modul `expert` di database **`geprek_es`**. Basis aturan IF–THEN + mesin inferensi forward chaining.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-ES-01 | Skema ES: `es_facts`, `es_rules`, `es_sessions`, `es_results` | — | P1 | BE-FND-04 | Tabel aturan, fakta, sesi, dan hasil tersedia |
| BE-ES-02 | Mesin inferensi forward chaining + fasilitas penjelasan | E1–E4 | P1 | BE-ES-01 | Aturan terpicu berurutan; alasan dan fakta yang dipakai dikembalikan |
| BE-ES-03 | Seed aturan contoh (R1–R3 dan lainnya) + definisi fakta | — | P1 | BE-ES-01 | Aturan contoh bisa langsung didemokan |
| BE-ES-04 | Endpoint konsultasi E1–E4 + baca fakta TPS saat konsultasi | E1–E4 | P1 | BE-ES-02, BE-TPS-13 | Konsultasi memakai stok/penjualan terbaru dari TPS |
| BE-ES-05 | CRUD aturan & fakta (Admin Pusat) | — | P2 | BE-IDN-04 | Aturan bisa diubah tanpa mengubah kode; prioritas & status aktif |

## Catatan teknis

- Fakta disimpan di `es_facts`; sumber fakta menunjuk ke TPS atau input pengguna.
- `es_rules.conditions` dan `conclusion` disimpan JSON agar fleksibel.
- `es_rules.source_article_id` = referensi logis ke artikel KMS.
- Contoh aturan:
  - R1: transaksi turun >20% vs minggu lalu DAN menu terlaris kosong ≥2 hari → penyebab ketersediaan; saran permintaan darurat.
  - R2: bahan segar berbau tidak normal ATAU suhu di atas SOP → tolak + retur.
  - R3: sisa umur simpan di bawah batas DAN stok banyak → FIFO + promo.
