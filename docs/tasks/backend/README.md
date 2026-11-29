# Task Backend

Backend Flask **modular monolith**, terhubung ke **tujuh database MySQL**:

`geprek_tps`, `geprek_oas`, `geprek_kms`, `geprek_mis`, `geprek_dss`, `geprek_es`, `geprek_eis`.

## Daftar file

| File | Modul / sistem | Database |
|---|---|---|
| [00-fondasi.md](00-fondasi.md) | Fondasi | semua |
| [01-identity-oas.md](01-identity-oas.md) | `identity`, `workflow`, `workforce`, `announcement` | `geprek_oas` |
| [02-tps-inti.md](02-tps-inti.md) | `organization`, `catalog`, `customer`, `sales`, `inventory` | `geprek_tps` |
| [03-rantai-pasok.md](03-rantai-pasok.md) | `procurement`, `distribution` | `geprek_tps` |
| [04-knowledge.md](04-knowledge.md) | `knowledge` | `geprek_kms` |
| [05-reporting-mis.md](05-reporting-mis.md) | `reporting` | `geprek_mis` |
| [06-decision-dss.md](06-decision-dss.md) | `decision` | `geprek_dss` |
| [07-expert-es.md](07-expert-es.md) | `expert` | `geprek_es` |
| [08-executive-eis.md](08-executive-eis.md) | `executive` | `geprek_eis` |
| [09-sinkronisasi-pengujian.md](09-sinkronisasi-pengujian.md) | Job + test | semua |

## Aturan dependensi (dari PRD 8.3 & 9.2)

1. Modul hanya memanggil modul lain lewat `services.py`.
2. Modul hanya menulis ke database miliknya.
3. Modul analitik membaca TPS lewat antarmuka baca atau salinan hasil sinkronisasi.
4. `identity` dan `organization` dipakai semua; modul TPS tidak bergantung pada modul analitik.
5. Event antar database lewat **outbox** + handler **idempotent** (`processed_events`).
6. Tidak ada foreign key / JOIN lintas database; referensi logis `BIGINT` divalidasi di service.

## Urutan pengerjaan

1. `00-fondasi.md` — XAMPP, 7 database, multi-bind, inisialisasi skema, event/outbox.
2. `01-identity-oas.md` — login, RBAC, cakupan, approval.
3. `02-tps-inti.md` → `03-rantai-pasok.md` — alur transaksi dan rantai pasok.
4. `04-knowledge.md` → `05-reporting-mis.md` → `06-decision-dss.md` → `07-expert-es.md` → `08-executive-eis.md`.
5. `09-sinkronisasi-pengujian.md` — job terjadwal dan pengujian inti.
