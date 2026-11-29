# Backend — Rantai Pasok

Modul `procurement` dan `distribution` di database **`geprek_tps`**. Melayani T6–T9, T12, dan usulan supplier.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-SUP-01 | `suppliers`, `supplier_branch`, `supplier_prices` (harga kontrak per wilayah) | T8 | P1 | BE-TPS-01 | Hanya supplier Approved yang melayani cabang bisa dipesan |
| BE-SUP-02 | `supplier_proposals` + alur rekomendasi/putusan | — | P2 | BE-SUP-01, BE-IDN-08 | Usulan Store Manager → rekomendasi Area Manager → putusan Procurement |
| BE-SUP-03 | `purchase_orders`, `purchase_order_items` | T12 | P3 | BE-SUP-01 | PO tersimpan dengan status dan item |
| BE-SUP-04 | `stock_requests`, `stock_request_items` + status approval | T6 | P1 | BE-TPS-08 | Permintaan berstatus `menunggu_approval` sampai keputusan |
| BE-SUP-05 | `delivery_orders`, `delivery_order_items` | T9 | P2 | BE-SUP-04 | Permintaan disetujui diproses menjadi pengiriman |
| BE-SUP-06 | `goods_receipts`, `goods_receipt_items` + selisih/retur | T7 | P1 | BE-SUP-05 | Stok bertambah; selisih jumlah/kondisi tercatat |
| BE-SUP-07 | Handler `GoodsReceived`: tambah stok + catat selisih (satu transaksi) | T7 | P1 | BE-TPS-08, BE-SUP-06 | Penerimaan dan mutasi stok atomik |
| BE-SUP-08 | Outbox TPS→OAS: `StockRequestSubmitted`, `VoidRequested` | T6, T11 | P1 | BE-TPS-12 | Approval dibuat di OAS tanpa duplikat |
| BE-SUP-09 | Handler `ApprovalDecided` di TPS: ubah status objek | T6 | P1 | BE-FND-06 | Keputusan OAS kembali ke TPS dan mengubah status permintaan/void |

## Catatan teknis

- Satu mesin approval (`workflow` di OAS) dipakai semua objek; batas nilai di `approval_rules`.
- `goods_receipts.source_type` membedakan asal dari delivery order atau supplier.
- Selisih penerimaan dicatat sebagai retur atau catatan, tidak menghapus riwayat.
- Status perantara harus tampil di API agar UI bisa menampilkan "menunggu approval".
