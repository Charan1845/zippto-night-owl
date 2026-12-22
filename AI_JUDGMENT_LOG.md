# M7 — AI Judgment Log

Running log of where AI assisted, how every output was independently verified, and concrete mistakes or edge cases caught during the build.

## Day 1 — Ingestion & Data Quality Audit (M1)
- **Where AI helped:** Scaffolded the reproducible ingestion (`src/download_data.py`) and M1 profiling script (`src/m1_data_audit.py`) to inspect all raw tables, foreign-key integrity, and the UTC-to-IST boundary reclassification impact.
- **How we verified:** Cross-checked row counts, exact vs. `order_id` duplicates, `source_system` vs. trailing-`Z` UTC timestamps (`102,224` exact 1:1 match with `legacy_pos`), and orphan refund counts (`0` orphans) programmatically.
- **Issues / edge cases caught:**
  - *Exact-row deduplication trap:* Running `drop_duplicates()` on raw rows only catches **1,133** duplicates, missing **2,569** duplicate `order_id` rows that differ solely in city spelling (`Mumbai` vs `mumbai`/`Bombay`) or `source_system`/timestamp format (`legacy_pos` UTC vs `app` IST, exact 5h30m pair). Verified zero conflicts on GMV, status, or customer ID across all 3,702 duplicate `order_id` pairs.
  - *Refund timestamp +6h offset:* Every `REFUNDED` row is stamped exactly **+6 hours** after its parent `DELIVERED` order, which shifts **4,303** night-order refunds into daytime hours and **33** pre-launch order refunds past the Sept 28 launch cutoff. Caught during our Day 1 code/data review — we enforce attributing refunds via the parent `order_id` join rather than the refund row's own timestamp (critical for Q2 and Q9).
  - *Day 1 script hygiene catch:* The initial hurried Day 1 commit hardcoded `1,794` and `1,547` in the Markdown template and deduplicated before normalizing city/UTC columns; refactored `src/m1_data_audit.py` to normalize first, assert zero post-normalization conflicts across all business columns, and compute every report figure dynamically.
  - *PowerShell download error:* Initial `Invoke-WebRequest` failed in non-interactive console mode (`Access is denied 0x5` progress bar bug); fixed via `curl.exe` and a pure-Python `src/download_data.py`.

## Day 2 — Cleaning Pipeline, MySQL 8.0 Schema & Q1–Q12 SQL Suite (M3)
- **Where AI helped:** Authored the deterministic cleaning script (`src/clean_data.py`), MySQL 8.0 DDL & CTE cleaning pipeline (`sql/01_schema.sql`, `sql/02_cleaning_pipeline.sql`), all 12 business-question SQL queries (`sql/03_business_questions_q1_q12.sql`), and the automated cross-verification runner (`src/run_day2_sql_audit.py`).
- **How we verified:** Executed all 12 SQL queries directly from `sql/03_business_questions_q1_q12.sql` and programmatically asserted 100% numerical agreement (`atol <= 0.02` on currency/percentages, exact match on counts) against independent pandas calculations.
- **Issues / edge cases caught:**
  - *Store-nights with zero orders (Q6/Q7):* Explicitly built a `calendar_nights` table (56 nights from `2026-09-28` to `2026-11-22`) cross-joined to `stores WHERE night_enabled = 1` (16 stores × 56 nights = 896 store-nights = ₹2,060,800) rather than counting `DISTINCT (store_id, order_date_ist)` from `orders_delivered`, ensuring zero-order store-nights are never silently dropped.
  - *Refund attribution join (Q2/Q9):* Joined `refunds` to `orders_delivered` on `parent_order_id = order_id` and filtered by the *parent* order's `since_launch` and `is_night` flags (preventing the +6h refund timestamp offset from leaking 4,303 night refunds into day and 33 pre-launch refunds into post-launch).
