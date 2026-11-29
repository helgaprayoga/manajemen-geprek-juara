# Backend — TPS Inti

Modul `organization`, `catalog`, `customer`, `sales`, `inventory` di database **`geprek_tps`**.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-TPS-01 | `organization`: `areas`, `branches`, `warehouses` | — | P1 | BE-FND-03 | Struktur pusat → area → cabang; gudang pusat/cabang |
| BE-TPS-02 | `catalog`: `menu_categories`, `menus`, `menu_branch_availability`, level pedas | — | P1 | BE-TPS-01 | Menu + harga + ketersediaan per cabang |
| BE-TPS-03 | `catalog`: `items`, `menu_ingredients` (BOM), `standard_cost`, `shelf_life_days` | — | P1 | BE-TPS-02 | Resep menu tersimpan; bahan punya satuan dan tipe |
| BE-TPS-04 | `customer`: tabel `customers` + register/login pelanggan | T4 | P1 | BE-FND-03 | Akun pelanggan terpisah dari staf; token `actor_type=customer` |
| BE-TPS-05 | `sales`: `orders`, `order_items`, `client_order_id` idempotent | T1, T4 | P1 | BE-TPS-02, BE-TPS-04 | Kirim ulang `client_order_id` sama tidak membuat pesanan ganda |
| BE-TPS-06 | `sales`: `payments` + transisi status pesanan | T1, T3 | P1 | BE-TPS-05 | `pending→confirmed→ready→completed`, `cancelled` dengan alasan |
| BE-TPS-07 | `sales`: payload tiket dapur + `voids` (pengajuan/approval) | T2, T11 | P1 | BE-TPS-06 | Tiket dapur tersedia; void menunggu approval |
| BE-TPS-08 | `inventory`: `stock_balances`, `stock_movements`, `stock_opnames` | T7, T10 | P1 | BE-TPS-03 | Saldo cepat dibaca; semua perubahan lewat mutasi |
| BE-TPS-09 | Handler `OrderPaid`: kurangi stok sesuai BOM dalam satu transaksi | T1 | P1 | BE-TPS-08 | Pembayaran dan pengurangan stok atomik di TPS |
| BE-TPS-10 | Handler `OrderVoided`: kembalikan stok dalam satu transaksi | T11 | P1 | BE-TPS-09 | Void disetujui mengembalikan stok sesuai resep |
| BE-TPS-11 | `expenses`: biaya operasional harian cabang | T13 | P3 | BE-TPS-01 | Pengeluaran tercatat per cabang/kategori/tanggal |
| BE-TPS-12 | Outbox TPS + `processed_events` | — | P1 | BE-FND-06 | Event TPS→OAS terkirim dan idempotent |
| BE-TPS-13 | Antarmuka baca-saja TPS untuk modul analitik | — | P1 | BE-FND-03 | MIS/DSS/ES/EIS membaca lewat koneksi read-only |

## Catatan teknis

- Stok dihitung dari `stock_movements` dan disimpan sebagai saldo di `stock_balances`.
- Jangan pernah menulis stok negatif tanpa mutasi tercatat.
- `orders.created_by` adalah referensi logis ke user OAS (tanpa FK).
- Semua query memakai ORM terparameter.
