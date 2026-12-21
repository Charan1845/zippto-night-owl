# M7 — AI Judgment Log

Running log of where AI assisted, how every output was independently verified, and concrete mistakes or edge cases caught during the build.

## Day 1 — Ingestion & Data Quality Audit (M1)
- **Where AI helped:** Scaffolded the reproducible ingestion (`src/download_data.py`) and M1 profiling script (`src/m1_data_audit.py`) to inspect all raw tables, foreign-key integrity, and the UTC-to-IST boundary reclassification impact.
- **How we verified:** Cross-checked row counts, exact vs. `order_id` duplicates, `source_system` vs. trailing-`Z` UTC timestamps (`102,224` exact 1:1 match with `legacy_pos`), and orphan refund counts (`0` orphans) programmatically.
- **Issues / edge cases caught:**
  - *Exact-row deduplication trap:* Running `drop_duplicates()` on raw rows only catches **1,133** duplicates, missing **2,569** duplicate `order_id` rows that differ solely in city spelling (`Mumbai` vs `mumbai`/`Bombay`) or `source_system`/timestamp format (`legacy_pos` UTC vs `app` IST, exact 5h30m pair). Verified zero conflicts on GMV, status, or customer ID across all 3,702 duplicate `order_id` pairs.
  - *PowerShell download error:* Initial `Invoke-WebRequest` failed in non-interactive console mode (`Access is denied 0x5` progress bar bug); fixed via `curl.exe` and a pure-Python `src/download_data.py`.
