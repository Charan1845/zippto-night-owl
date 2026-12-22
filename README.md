# 🦉 Zippto Night Owl — Midnight Delivery Analytics

> **Settling the CFO vs. Growth debate with audited data:** Evaluating Zippto's midnight–4 AM IST grocery delivery launch across 4 Indian cities (16 weeks, 340K raw order rows) and its randomized free-delivery experiment.

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MySQL 8.0](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit%20%2B%20Plotly-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Progress](https://img.shields.io/badge/Progress-Day%202%20of%206%20(M1%20%26%20M3%20Audited)-2ea44f)](#deliverables--6-day-roadmap)

---

## Executive Context

Zippto, a 10-minute grocery app, launched **midnight–4 AM IST** delivery 8 weeks ago across **Bengaluru, Mumbai, Gurugram, and Hyderabad** (16 night-enabled dark stores out of 28), while simultaneously running a randomized **free-delivery experiment** (`free_delivery` vs. `control`, 42,000 assigned users).

- **CFO's view:** Night operations burn cash due to higher rider payouts (₹58 vs. ₹34/order), ₹2,300/store-night fixed overhead, and waived delivery fees.
- **Growth's view:** Night delivery drives strong habit formation (85.7% repeat rate) and incremental volume (+14.85% lift from free delivery).

This repository provides a fully reproducible, end-to-end analytics pipeline — from raw data forensics (M1) and MySQL 8.0 SQL auditing (M3) to unit economics (M2), causal experiment readout (M4), an interactive Streamlit dashboard (M5), and a 1-page CFO decision memo (M6).

---

## At-a-Glance Audited Metrics (Since Launch: Weeks 9–16)

| Metric | Night (`00:00–04:00 IST`) | Day (`04:00–24:00 IST`) | Takeaway |
| :--- | ---: | ---: | :--- |
| **Clean Delivered Orders** | **29,343** (16.89%) | **144,383** (83.11%) | 173,726 total since launch (`316,981` all 16w) |
| **Average Order Value (GMV)** | **₹475.08** | **₹575.30** | Night baskets are ₹100.22 smaller (-17.4%) |
| **On-Time Delivery %** | **80.31%** | **66.58%** | Night uses a 15-min SLA vs. 10-min Day SLA |
| **Refund Rate (% of GMV)** | **2.72%** | **1.81%** | +91 bps higher refund rate at night |
| **Contribution Margin / Order** | **-₹21.52** | **+₹97.17** | Negative across all 4 cities (worst: Hyderabad `-₹52.14`) |
| **Night Repeat Rate (2+ orders)** | **85.72%** | — | 7,687 / 8,968 night buyers placed 2+ night orders |
| **Free-Delivery Experiment Lift** | **+14.85%** | — | `0.7467` vs. `0.6501` night orders / assigned user |

> Full SQL queries and verified outputs: **[`reports/m3_q1_q12_answers.md`](reports/m3_q1_q12_answers.md)** | Full data audit: **[`reports/m1_data_quality_audit.md`](reports/m1_data_quality_audit.md)**

---

## Pipeline Architecture

```text
data/raw/ (zippto_night_owl_v1.1.zip)
   │
   ├──► src/m1_data_audit.py         ──► reports/m1_data_quality_audit.md & .json
   │       • Profiles 340,249 raw rows & catalogs all 5 planted quality issues
   │       • Catches exact-row dedup trap (2,569 non-exact duplicate order_ids)
   │       • Catches +6h refund timestamp offset (4,303 night/day misclassifications)
   │
   ├──► src/clean_data.py            ──► data/clean/ (normalized CSV tables)
   │       • Normalizes 13 city variants -> 4 canonical cities (0 mismatches)
   │       • Converts 102,224 UTC ('Z') timestamps -> IST (+05:30)
   │       • Deduplicates deterministically (-3,702) & drops test orders (-900)
   │       • Separates 10,005 refunds linked to parent_order_id (0 orphans)
   │
   └──► src/run_day2_sql_audit.py    ──► reports/m3_q1_q12_answers.md & .json
           • Executes sql/01_schema.sql, 02_cleaning_pipeline.sql, 03_business_questions_q1_q12.sql
           • Cross-verifies all 12 SQL answers 100% against independent pandas logic
```

---

## Repository Structure

```text
zippto-night-owl/
├── app/                                  # Live Streamlit + Plotly dashboard (Day 5 — M5)
├── data/
│   ├── raw/                              # Downloaded via src/download_data.py (gitignored)
│   └── clean/                            # Generated via src/clean_data.py (gitignored)
├── notebooks/                            # Exploratory & statistical notebooks (Days 3–4)
├── reports/
│   ├── m1_data_quality_audit.md          # M1: Complete data quality audit & funnel
│   ├── m1_audit_summary.json             # Machine-readable M1 audit metrics
│   ├── m3_q1_q12_answers.md              # M3: Audited Q1–Q12 answer table + SQL queries
│   └── m3_q1_q12_answers.json            # Machine-readable M3 answers
├── sql/
│   ├── 01_schema.sql                     # MySQL 8.0 normalized DDL (raw + clean + calendar_nights)
│   ├── 02_cleaning_pipeline.sql          # Pure MySQL 8.0 CTE cleaning pipeline
│   └── 03_business_questions_q1_q12.sql  # Audited Q1–Q12 business queries
├── src/
│   ├── download_data.py                  # Reproducible dataset downloader (v1.1)
│   ├── m1_data_audit.py                  # Day 1: M1 data profiling & integrity assertions
│   ├── clean_data.py                     # Day 2: Deterministic cleaning pipeline
│   └── run_day2_sql_audit.py             # Day 2: SQL execution, pandas cross-check & M3 exporter
├── AI_JUDGMENT_LOG.md                    # M7: Running log of AI assistance, checks & catches
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Clone and set up virtual environment
git clone https://github.com/Charan1845/zippto-night-owl.git
cd zippto-night-owl
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 2. Download dataset & run Day 1 M1 Data Quality Audit
python src/download_data.py
python src/m1_data_audit.py

# 3. Run Day 2 Cleaning Pipeline + SQL Q1–Q12 Audit & Pandas Cross-Check
python src/run_day2_sql_audit.py

# (Optional) Execute the full schema + CTE pipeline + Q1–Q12 against a local MySQL 8.0 server:
# set MYSQL_USER=root && set MYSQL_PASSWORD=your_password
python src/run_day2_sql_audit.py --mysql
```

---

## Deliverables & 6-Day Roadmap

| Day | Milestone | Status | Key Artifact |
| :--- | :--- | :---: | :--- |
| **Day 1** | **M1** — Data Quality Audit & Forensics | ✅ Done | [`reports/m1_data_quality_audit.md`](reports/m1_data_quality_audit.md) |
| **Day 2** | **M3** — MySQL 8.0 Pipeline & Audited Q1–Q12 SQL Suite | ✅ Done | [`reports/m3_q1_q12_answers.md`](reports/m3_q1_q12_answers.md) |
| **Day 3** | **M2** — Unit Economics & Contribution Margin Model | ⏳ Next | City × hour-band margin build-up & breakeven analysis |
| **Day 4** | **M4** — Free-Delivery Experiment Readout & Novelty Analysis | ⬜ Planned | Randomization check, CIs, significance, weekly decay |
| **Day 5** | **M5** — Live Streamlit Dashboard + Bonus Modules | ⬜ Planned | Interactive dashboard, halo effect, 4-week forecast, ask-the-data |
| **Day 6** | **M6 & M7** — 1-Page CFO Memo, Final PDF Report & AI Judgment Log | ⬜ Planned | [`AI_JUDGMENT_LOG.md`](AI_JUDGMENT_LOG.md) + final PDF |

---

## Key Data Quality Catches ([`AI_JUDGMENT_LOG.md`](AI_JUDGMENT_LOG.md))

- **Non-exact duplicate `order_id` trap:** Naive `drop_duplicates()` removes only **1,133** rows, missing **2,569** duplicate `order_id` pairs that differ solely in city spelling (`Mumbai`/`Bombay`) or UTC vs. IST `source_system`. Normalizing first confirms **0 business-field conflicts** across all **3,702** duplicate pairs.
- **UTC → IST midnight boundary shift:** Converting **102,224** `legacy_pos` UTC timestamps to IST reclassifies **8,769** delivered orders from Day → Night and **6,715** from Night → Day.
- **+6h refund timestamp offset:** Every `REFUNDED` row is stamped exactly **+6 hours** after its parent order — filtering refunds by their own timestamp would misclassify **4,303** night/day refunds and **33** pre/post-launch refunds. All queries join `refunds.parent_order_id = orders_delivered.order_id`.
- **Zero-order store-nights safeguard:** Fixed night store cost (`₹2,300/store/night`) is computed via an explicit `stores × calendar_nights` cross-join (`16 × 56 = 896` store-nights = `₹2,060,800`), never by counting active order dates.
