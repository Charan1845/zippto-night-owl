# Zippto Night Owl — Midnight Delivery Analytics

Evaluating Zippto's midnight–4 AM IST delivery launch (4 cities, 16 weeks of data, ~340K raw order rows) and its randomized free-delivery experiment to settle the CFO vs. Growth debate.

## Tech Stack
- **Data & Pipeline:** Python 3.12 (`pandas`, `numpy`, `scipy`, `sqlalchemy`, `pymysql`)
- **Database & SQL:** MySQL 8.0
- **Live Dashboard:** Streamlit + Plotly
- **Deliverables:** Public GitHub repo, SQL query suite (Q1–Q12), live dashboard, 1-page CFO memo, and final PDF report

## Repository Structure
```text
zippto-night-owl/
├── app/                   # Streamlit dashboard (Day 5)
├── data/
│   ├── raw/               # Raw dataset (run src/download_data.py; large CSVs gitignored)
│   └── clean/             # Cleaned tables (Day 2)
├── notebooks/             # Exploratory & statistical notebooks
├── reports/               # M1 audit, M3 Q1–Q12 answers, CFO memo, final PDF report
├── sql/
│   ├── 01_schema.sql      # MySQL 8.0 normalized DDL (raw + clean + calendar_nights)
│   ├── 02_cleaning_pipeline.sql  # Pure MySQL 8.0 cleaning pipeline
│   └── 03_business_questions_q1_q12.sql  # Audited Q1–Q12 SQL queries
├── src/
│   ├── download_data.py   # Reproducible dataset downloader
│   ├── m1_data_audit.py   # Day 1 M1 data quality audit script
│   ├── clean_data.py      # Day 2 deterministic cleaning pipeline -> data/clean/
│   └── run_day2_sql_audit.py  # Day 2 SQL executor, pandas cross-check & M3 exporter
├── AI_JUDGMENT_LOG.md     # Running M7 AI judgment log
└── requirements.txt
```

## Quick Start
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/download_data.py
python src/m1_data_audit.py
python src/run_day2_sql_audit.py          # runs cleaning + SQL Q1–Q12 + pandas cross-check
# Optional: execute directly against a local MySQL 8.0 server:
# python src/run_day2_sql_audit.py --mysql
```

## 6-Day Progress Log
- [x] **Day 1 (Dec 21–22):** Project setup, reproducible ingestion, and full **M1 Data Quality Audit** (`reports/m1_data_quality_audit.md`) — identified 3,702 duplicate `order_id` rows (only 1,133 exact duplicates; 2,569 differ only in city spelling or UTC/IST `source_system` representation), 102,224 UTC-stamped rows (`legacy_pos`), 102,359 non-canonical city spellings, 917 raw test rows, 10,128 negative refund rows, and the +6h refund timestamp offset.
- [x] **Day 2 (Dec 22):** Deterministic cleaning pipeline (`src/clean_data.py`), MySQL 8.0 schema & SQL cleaning pipeline (`sql/01_schema.sql`, `sql/02_cleaning_pipeline.sql`), and audited SQL answers for **Q1–Q12 (M3)** (`sql/03_business_questions_q1_q12.sql`, `reports/m3_q1_q12_answers.md`) cross-verified 100% against pandas.
- [ ] **Day 3:** Unit economics & contribution margin model (M2)
- [ ] **Day 4:** Free-delivery experiment readout & novelty analysis (M4)
- [ ] **Day 5:** Live Streamlit dashboard (M5) + Bonus modules
- [ ] **Day 6:** 1-page CFO memo (M6), final PDF report, M7 AI Judgment log, walkthrough prep
