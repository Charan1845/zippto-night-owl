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

## Day 3 — Unit Economics & Contribution Margin Model (M2)
- **Where AI helped:** Built the simple, review-ready M2 SQL suite (`sql/04_unit_economics_m2.sql`), unit economics model and chart generator (`src/m2_unit_economics.py`), and M2 notebook (`notebooks/01_m2_unit_economics.ipynb`).
- **How we verified:** Cross-checked the M2 model's Night (`-₹21.52`) and Day (`+₹97.17`) contribution margins and worst-city ranking (`Hyderabad: -₹52.14`) programmatically against `reports/m3_q1_q12_answers.json` (Q6/Q7).
- **Issues / edge cases caught:**
  - *Empty 04:00–06:00 hour band:* Initial hour-band bucketing included `Early Morning (04-06)` based on `cost_rider_by_hour.csv`, which produced a `nan` row because Zippto has zero orders between 04:00 and 06:00 IST. Removed the empty bucket so only active operating bands (`Night 00–04`, `Day 06–22`, `Late Evening 22–24`) appear.
  - *Hardcoded executive summary drift:* First draft of `export_report` had estimated control-group city margins in prose (`+₹10.69` / `+₹3.13`) instead of reading the computed values (`Bengaluru +₹10.67`, `Mumbai +₹4.52`). Refactored `export_report` to pull every single narrative number directly from computed dataframes.

## Day 4 — Free-Delivery Experiment Readout & Novelty Analysis (M4)
- **Where AI helped:** Built the statistical testing script (`src/m4_experiment_readout.py`), novelty-decay and confidence-interval charts (`reports/figures/m4_*.png`), and M4 notebook (`notebooks/02_m4_experiment_readout.ipynb`).
- **How we verified:** Cross-checked night orders per assigned user (`0.7467` vs. `0.6501`) and % lift (`+14.85%`) programmatically against `reports/m3_q1_q12_answers.json` (Q12), and inspected every p-value and 95% CI table line-by-line.
- **Issues / edge cases caught:**
  - *Overstated balance claim caught on review:* Initial prose claimed "all pre-launch Weeks 1–8 metrics show zero statistically significant imbalance," whereas the actual balance table showed Pre-Launch Active User Rate was +1.05 pp higher in `free_delivery` (86.82% vs. 85.77%, p = 0.0017) while pre-launch orders/user, GMV/user, and AOV were cleanly balanced. Updated the executive summary to disclose this covariate difference transparently.
  - *Novelty decay hidden in 8-week average:* Looking only at the pooled +14.85% lift hides that Week 9 started at +36.57% and decayed to +7.47% in Week 15 (p = 0.062) and -0.03% in Week 16 (p = 0.994), proving the free-delivery subsidy is transient and value-destructive (-₹12.48 night variable margin/user).

## Day 5 — Live Streamlit Dashboard (M5) & Bonus Modules
- **Where AI helped:** Built the daytime halo DiD and 4-week night demand forecast (`src/bonus_analysis.py`) and the interactive 4-tab Streamlit dashboard (`app/dashboard.py`) with sidebar filters, store-level drill-down, Plotly visuals, and an "Ask the Data" chat tab.
- **How we verified:** Ran `streamlit.testing.v1.AppTest` against `app/dashboard.py` to confirm zero runtime exceptions and exact KPI agreement (`173,726` orders since launch, `₹9.51 Cr` net GMV, `₹558.37` AOV, `68.90%` on-time). Verified the 4-week forecast with a 2-week holdout backtest (`MAPE = 4.61%`).
- **Issues / edge cases caught:**
  - *Streamlit 1.69 API deprecation:* Initial dashboard used `use_container_width=True`, which triggered deprecation warnings in `AppTest` under Streamlit 1.69. Updated all chart/table/button calls to `width="stretch"` for clean, warning-free execution.
  - *Selection bias in daytime halo:* A naive post-launch comparison could misread baseline heavy buyers as a night-to-day halo; using Difference-in-Differences (Pre Weeks 1–8 vs. Post Weeks 9–16) confirmed there is **no** positive daytime halo (`-0.053` day orders/user, `p = 0.0889`).

## Day 6 — Dashboard BI Polish, 1-Page CFO Memo (M6) & Final Executive PDF Report
- **Where AI helped:** Refined `app/dashboard.py` into a flat senior-analyst BI interface with live filters across all 4 tabs and City→Store→Hour drill-down, drafted the 1-page CFO memo (`reports/m6_cfo_memo.md`), and built the automated executive PDF generator (`src/build_final_pdf.py` → `reports/zippto_night_owl_final_report.pdf`).
- **How we verified:** Ran `AppTest` asserting exact dashboard agreement with Q6 (`-₹21.52`), Q7 (`Hyderabad -₹52.14`), Q8 (`85.72%`), and Q12 (`+14.85%`) in both Light and Dark modes, and visually inspected every page of the rendered PDF report.
- **Issues / edge cases caught:**
  - *Dashboard UI & Dark Mode polish:* Initial UI had decorative AI-style pills, fake green `↑` arrows on non-delta subtitles, a blended green margin banner that obscured Night's loss, and low-contrast Dark Mode titles/delta pills. Replaced with a flat hairline header, semantic arrows only on true signed metrics, a Day vs. Night split strip, and full Dark Mode contrast overrides.
  - *PDF table text overflow:* First draft of `build_final_pdf.py` used single-line `FPDF.cell()`, causing long answers in Q2/Q12 and M7 to overflow column borders. Replaced with `fpdf2`'s native auto-wrapping `pdf.table()` and visually verified clean wrapping on every page.
