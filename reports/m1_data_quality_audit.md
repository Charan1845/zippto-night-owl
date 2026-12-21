# M1 — Data Quality Audit Report (Zippto Night Owl v1.1)

## 1. Raw Dataset Inventory

| Table | Raw Rows | Notes |
| :--- | ---: | :--- |
| `orders.csv` | 340,249 | Contains duplicates, city typos, mixed UTC/IST timestamps, test orders, and negative refund rows |
| `customers.csv` | 42,000 | Unique customers: 42,000 |
| `stores.csv` | 28 | 4 cities × 7 stores (4 night-enabled per city = 16 total) |
| `riders.csv` | 240 | Unique riders: 240 |
| `experiment_assignment.csv` | 42,000 | `free_delivery` vs `control` assigned 2026-09-28 |

## 2. Planted Data Quality Issues & Fixes

| Issue | Raw Rows Affected | Fix Applied |
| :--- | ---: | :--- |
| **Duplicate order rows** | 3,702 | Deduplicated on `order_id` AFTER normalizing city spellings and UTC→IST timestamps. Exact full-row duplicates = 1,133; the other 2,569 pairs represent the same order ingested with differing city spelling (1,794) and/or UTC vs IST `source_system` (1,547) — zero conflicts on GMV, status, or customer. |
| **Mixed UTC & IST timestamps** | 102,224 | Converted `legacy_pos` ISO-8601 `Z` (UTC) timestamps to IST (`UTC + 05:30`) before assigning day/night windows |
| **City spelling variants** | 102,359 | Trimmed whitespace and mapped all variants (`bengaluru `, `mumbai`, `bangalore`, `gurgaon`, etc.) to canonical 4-city names matching `stores.csv` |
| **Test orders (`is_test = True`)** | 917 | Excluded all rows where `is_test = True` (900 post-deduplication) |
| **Refunds as negative rows** | 10,128 | Separated `status = 'REFUNDED'` (`-R` suffix, negative GMV) into a dedicated `refunds` table joined to parent `order_id` (orphan refunds: 0) |

## 3. Cleaning Funnel (Before vs. After)

| Stage | Row Count | Delta |
| :--- | ---: | ---: |
| Raw `orders.csv` | 340,249 | — |
| After deduplication (`order_id`) | 336,547 | -3,702 |
| After removing test orders | 335,647 | -900 |
| **Clean `DELIVERED` orders (all 16 weeks)** | **316,981** | Excludes `REFUNDED` & non-delivered |
| Clean `DELIVERED` orders since launch (≥ 2026-09-28 IST) | 173,726 | Weeks 9–16 |

## 4. Why UTC → IST Conversion Matters

- Delivered orders originally stamped in UTC: **95,320**
- Reclassified from Day → Night (00:00–04:00 IST): **8,835**
- Reclassified from Night → Day after IST shift: **6,767**

## 5. Raw City Spellings Found

- `'Bengaluru'`: 80,300
- `'Mumbai'`: 72,839
- `'Gurugram'`: 42,640
- `'Hyderabad'`: 42,111
- `'Bombay'`: 15,687
- `'mumbai'`: 15,577
- `'bengaluru '`: 11,624
- `'Bangalore'`: 11,578
- `'BLR'`: 11,501
- `'Gurgaon'`: 9,228
- `'gurugram'`: 9,088
- `'hyderabad '`: 9,041
- `'Hyd'`: 9,035
