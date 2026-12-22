# M1 — Data Quality Audit Report (Zippto Night Owl v1.1)

## 1. Raw Dataset Inventory

| Table | Raw Rows | Notes |
| :--- | ---: | :--- |
| `orders.csv` | 340,249 | Contains duplicates, city typos, mixed UTC/IST timestamps, test orders, and negative refund rows |
| `customers.csv` | 42,000 | Unique customers: 42,000 (0 nulls, 0 duplicates) |
| `stores.csv` | 28 | 4 cities × 7 stores (4 night-enabled per city = 16 total) |
| `riders.csv` | 240 | Unique riders: 240 |
| `experiment_assignment.csv` | 42,000 | `free_delivery` (21,098) vs `control` (20,902), assigned 2026-09-28 |

## 2. Planted Data Quality Issues & Fixes

| Issue | Raw Rows Affected | Fix Applied |
| :--- | ---: | :--- |
| **Duplicate order rows** | 3,702 | Normalized city spellings and UTC→IST timestamps **first**, then deduplicated on `order_id`. Exact full-row duplicates = 1,133; the other 2,569 pairs differ only in raw city spelling (1,794) and/or UTC vs IST `source_system` (1,547) — verified **0 conflicts** across all business fields post-normalization. |
| **Mixed UTC & IST timestamps** | 102,224 | Converted all `legacy_pos` ISO-8601 `Z` (UTC) timestamps to IST (`UTC + 05:30`) before assigning day/night windows (`00:00–04:00` IST). |
| **City spelling variants** | 102,359 | Trimmed whitespace and mapped all 13 raw variants to the 4 canonical city names matching `stores.csv` (0 unmapped rows, 0 store/customer mismatches). |
| **Test orders (`is_test = True`)** | 917 | Excluded all `is_test = True` rows (900 post-deduplication; also accounts for all 917 missing customer FKs). |
| **Refunds as negative rows** | 10,128 | Separated `status = 'REFUNDED'` (`-R` suffix, negative GMV) into a dedicated `refunds` table (10,005 post-dedup; 66 full, 9,939 partial; 0 orphans; 100% linked to `DELIVERED` parents). |

## 3. Cleaning Funnel (Before vs. After)

| Stage | Row Count | Delta |
| :--- | ---: | ---: |
| Raw `orders.csv` | 340,249 | — |
| After deduplication (`order_id`) | 336,547 | -3,702 |
| After removing test orders | 335,647 | -900 |
| — Clean `REFUNDED` rows (moved to `refunds` table) | 10,005 | Joined to parent `order_id` |
| — Clean `CANCELLED` rows (excluded from delivered) | 8,661 | Excluded |
| **Clean `DELIVERED` orders (all 16 weeks)** | **316,981** | **2026-08-03 to 2026-11-22 IST** |
| Clean `DELIVERED` orders since launch (≥ 2026-09-28 IST) | 173,726 | Weeks 9–16 |

## 4. Critical Boundary Findings

### A. UTC → IST Conversion Impact (Delivered Orders)
- Delivered orders originally stamped in UTC (`legacy_pos`): **94,603**
- Reclassified from **Day → Night** (00:00–04:00 IST): **8,769**
- Reclassified from **Night → Day** after IST shift: **6,715**

### B. Refund Timestamp Offset (+6 Hours vs. Parent Order)
- Every `REFUNDED` row is stamped exactly **+6 hours** after its parent `DELIVERED` order.
- Filtering refunds by their own timestamp instead of joining to the parent order would misclassify **4,303 night/day refunds** and **33 pre/post-launch refunds**.
- **Rule applied:** Always join `refunds` to `orders` on `parent_order_id = order_id` and attribute refunds to the parent order's timestamp, day/night flag, and city.

### C. Post-Clean Referential & Business Integrity Checks
- Missing customer/store/rider FKs on delivered orders: **0**
- Order city vs. store/customer city mismatches: **0 / 0**
- Null `delivered_minutes` on delivered orders: **0**
- Night orders pre-launch or at `night_enabled = False` stores: **0 / 0**
- Orders at exact `04:00:00` boundary: **0** (confirms `00:00 <= t < 04:00` IST is unambiguous)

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
