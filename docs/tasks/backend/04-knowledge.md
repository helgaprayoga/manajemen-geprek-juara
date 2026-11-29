# Backend — Knowledge (KMS)

Modul `knowledge` di database **`geprek_kms`**.

| ID | Task | PRD | Prio | Depends | Kriteria selesai |
|---|---|---|---|---|---|
| BE-KMS-01 | `knowledge_articles` + `article_versions` (versi & riwayat) | K1, K2, K3 | P1 | BE-FND-03 | Artikel SOP/resep/FAQ punya versi saat ini dan riwayat |
| BE-KMS-02 | `tags`, `article_tags`, pencarian kata kunci | K5 | P2 | BE-KMS-01 | Pencarian dan filter tag berfungsi |
| BE-KMS-03 | `training_modules`, `training_questions`, `training_progress` | K4 | P2 | BE-KMS-01 | Modul, soal, skor, dan progres per user (referensi logis) |
| BE-KMS-04 | API baca/tulis + izin (semua staf baca, Admin Pusat tulis) | K1–K5 | P1 | BE-IDN-04 | Role tanpa izin tulis ditolak; staf bisa membaca |

## Catatan teknis

- `training_progress.user_id` adalah referensi logis ke user OAS.
- `es_rules.source_article_id` boleh merujuk artikel KMS sebagai referensi logis.
- Konten hanya dikelola Admin Pusat; tidak ada kontribusi pengalaman cabang.
