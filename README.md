<div align="center">

# Zippto Night Owl — Midnight Delivery Analytics

### Do midnight deliveries burn cash, or build a habit? An audited answer.

*End-to-end analysis of Zippto's 00:00–04:00 IST delivery launch across 4 Indian cities (16 weeks, 340,249 raw order rows) and its randomised free-delivery experiment.*

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MySQL 8.0](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-BI_Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](app/dashboard.py)
[![Status](https://img.shields.io/badge/Deliverables-M1--M7_+_Bonus_Complete-0F766E?style=for-the-badge)](#deliverables-checklist)

**[Final Executive PDF Report (7 Pages)](reports/zippto_night_owl_final_report.pdf)** · **[1-Page CFO Memo (M6)](reports/m6_cfo_memo.md)** · **[Q1–Q12 Answer Table (M3)](reports/m3_q1_q12_answers.md)** · **[Unit Economics (M2)](reports/m2_unit_economics.md)** · **[Experiment Readout (M4)](reports/m4_experiment_readout.md)** · **[Bonus Analysis](reports/bonus_analysis.md)** · **[AI Judgment Log (M7)](AI_JUDGMENT_LOG.md)**

</div>

---

## Executive Verdict

> [!IMPORTANT]
> **Keep night delivery selectively — do NOT shut it down nationwide, and END the free-delivery subsidy immediately.**
>
> Both sides of the debate are half right: blended night operations lost **₹6.32L over 8 weeks** (`-₹21.52/order`), yet **85.72%** of night buyers repeat (`7,687 / 8,968`). The losses are concentrated in **waived delivery fees**, **low-density stores in Gurugram & Hyderabad**, and the **03:00–04:00 AM dead hour**:
> 1. **Restore the ₹25 night fee across all 4 cities** — immediately turns **Bengaluru (`+₹10.67/order`)** and **Mumbai (`+₹4.52/order`)** profitable at current volumes.
> 2. **Trim 03:00–04:00 AM (operate 00:00–03:00 IST)** — Hour 3 is only **10.1%** of night orders (`2,963`) yet drives **₹3.69L** of loss (`-₹124.64/order`, **58%** of total night losses).
> 3. **Consolidate Gurugram & Hyderabad from 4 → 2 night stores each** (keep all 4 in Bengaluru & Mumbai) — doubles store-night density from ~23 to ~46 orders/store-night, above the ~37-order paid-fee breakeven.

---

## Headline Audited Metrics (Weeks 9–16, Since Launch)

| Metric | Night (`00:00–04:00 IST`) | Day (`04:00–24:00 IST`) | Key Takeaway |
| :--- | ---: | ---: | :--- |
| **Clean Delivered Orders** | **29,343** | **144,383** | Night is **16.89%** of volume (`316,981` across all 16 weeks) |
| **Average Order Value (GMV)** | **₹475.08** | **₹575.30** | Night baskets are **17.4% smaller** (`-₹100.22`) |
| **On-Time Delivery %** | **80.31%** | **66.58%** | Night uses a 15-min SLA vs. 10-min Day SLA |
| **Refund Rate (% of GMV)** | **2.72%** | **1.81%** | Night refunds are **+0.91 pp** higher |
| **Contribution Margin / Order** | **−₹21.52** | **+₹97.17** | Positive variable margin (`+₹48.71`) offset by `₹70.23` fixed store cost |
| **Night Repeat Rate (2+ orders)** | **85.72%** | — | `7,687 / 8,968` night buyers placed 2+ night orders |
| **Free-Delivery Experiment Lift** | **+14.85%** | — | `p < 0.0001` pooled; **decays to `-0.03%` by Week 16** (`p = 0.994`), destroying `-₹12.48`/user |
| **Daytime Halo Effect (DiD)** | **−0.053 ord/user** | — | Not significant (`p = 0.0889`) — **no daytime cross-subsidy** |

---

## Visual Evidence

### 1. Unit Economics: Paid (`₹25`) vs. Free (`₹0`) Delivery by City (M2)
![Night Contribution Margin by City and Delivery Fee Group](reports/figures/m2_city_night_margin.png)

### 2. Experiment Novelty Decay: Free-Delivery Lift Fades to Zero by Week 16 (M4)
![Weekly Free-Delivery Novelty Lift](reports/figures/m4_weekly_novelty_lift.png)

---

## Audited Answers to the 12 Business Questions (M3)

Every query in [`sql/03_business_questions_q1_q12.sql`](sql/03_business_questions_q1_q12.sql) is executed directly and cross-verified 100% against independent pandas logic via [`src/run_day2_sql_audit.py`](src/run_day2_sql_audit.py).

| # | Business Question | Audited Answer |
| :-: | :--- | :--- |
| **Q1** | Clean delivered orders (all 16 weeks) | **316,981** |
| **Q2** | Net GMV (GMV minus refunds) by city since launch, ranked | #1 **Bengaluru** ₹32,123,771.74 · #2 **Mumbai** ₹29,164,027.49 · #3 **Gurugram** ₹17,017,372.66 · #4 **Hyderabad** ₹16,815,852.52 |
| **Q3** | Share of orders since launch that are night orders (%) | **16.89%** (`29,343 / 173,726`) |
| **Q4** | Average order value (GMV), night vs. day since launch | Night **₹475.08** · Day **₹575.30** |
| **Q5** | On-time % (within promised minutes), night vs. day | Night **80.31%** · Day **66.58%** |
| **Q6** | Contribution margin per order, night vs. day since launch | Night **−₹21.52** · Day **+₹97.17** |
| **Q7** | City with the most negative contribution margin per night order | **Hyderabad** (**−₹52.14**/order across 5,061 night orders) |
| **Q8** | Night repeat rate (% of night buyers placing 2+ night orders) | **85.72%** (`7,687 / 8,968` customers) |
| **Q9** | Refund rate (refunded GMV as % of GMV), night vs. day | Night **2.72%** · Day **1.81%** |
| **Q10** | Duplicate order rows removed | **3,702** |
| **Q11** | Raw rows with timestamps stamped in UTC | **102,224** |
| **Q12** | Night orders per assigned user (`free_delivery` vs. `control`) & lift | Free **0.7467** · Control **0.6501** · Lift **+14.85%** |

Full SQL queries and output tables: **[`reports/m3_q1_q12_answers.md`](reports/m3_q1_q12_answers.md)**

---

## Data Quality Audit & Traps Caught (M1)

**Cleaning Funnel:** `340,249` raw → `336,547` deduplicated (`-3,702`) → `335,647` excluding test orders (`-900`) → **`316,981` clean delivered orders** (`10,005` refunds moved to `refunds` table; `8,661` cancelled excluded).

| Issue | Raw Rows | Fix Applied |
| :--- | ---: | :--- |
| Duplicate orders | 3,702 | Normalize city + UTC→IST **first**, then deduplicate on `order_id` (`1,133` exact + `2,569` non-exact; 0 conflicts) |
| Mixed UTC & IST timestamps | 102,224 | Convert `legacy_pos` (`...Z`) UTC timestamps to IST (`+05:30`) before assigning the `00:00–04:00` night window |
| City spelling variants | 102,359 | Trim and map 13 raw variants (`Bombay`, `BLR`, `Gurgaon`, etc.) to 4 canonical cities (0 mismatches) |
| Test orders (`is_test = True`) | 917 | Exclude all test rows (`900` post-dedup; explains all `917` missing customer FKs) |
| Refunds as negative rows | 10,128 | Split `status = REFUNDED` (`-R` suffix) into a dedicated `refunds` table joined via `parent_order_id` (0 orphans) |

<details>
<summary><b>Three Critical Data Traps Caught</b></summary>

1. **Non-exact duplicate trap:** Naive `drop_duplicates()` catches only **1,133** duplicates, missing **2,569** duplicate `order_id` pairs differing only in city spelling or UTC/IST `source_system`.
2. **Midnight UTC→IST boundary shift:** Converting UTC timestamps reclassifies **8,769** delivered orders from Day → Night and **6,715** from Night → Day.
3. **+6 hour refund timestamp offset:** Every `REFUNDED` row is stamped exactly **+6 hours** after its parent order. Filtering refunds by their own timestamp would misclassify **4,303** night/day refunds and **33** pre/post-launch refunds. All queries attribute refunds via `parent_order_id`.

</details>

---

## Architecture & Pipeline

```mermaid
flowchart LR
    A[("Raw Dataset<br/>340,249 rows")] --> B["m1_data_audit.py<br/>M1 Audit"]
    A --> C["clean_data.py<br/>Normalize · Dedupe · Split"]
    C --> D[("data/clean/<br/>316,981 delivered · 10,005 refunds")]
    D --> E["run_day2_sql_audit.py<br/>MySQL 8.0 SQL ↔ pandas (M3)"]
    D --> F["m2_unit_economics.py<br/>Waterfall · Breakeven (M2)"]
    D --> G["m4_experiment_readout.py<br/>Balance · CIs · Novelty (M4)"]
    D --> H["bonus_analysis.py<br/>Halo DiD · 4W Forecast"]
    D --> I["app/dashboard.py<br/>Live Streamlit BI (M5)"]
    E & F & G & H --> J["build_final_pdf.py<br/>7-Page Executive PDF (M6)"]
```

**Margin Formula (`cost_sheet.json`):**
```text
Net Revenue         = 22% × (GMV − Discount) + Delivery Fee
Contribution Margin = Net Revenue − Rider Cost (₹58 night / ₹42 late eve / ₹34 day) − ₹7 Packaging − Night Store Cost
Night Store Cost    = ₹2,300 × 16 night-enabled stores × 56 calendar nights = ₹20.61L (includes zero-order store-nights)
```

---

## Quick Start

```bash
git clone https://github.com/Charan1845/zippto-night-owl.git
cd zippto-night-owl

python -m venv .venv
.venv\Scripts\activate               # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python src/download_data.py          # Download & extract Zippto Night Owl v1.1 into data/raw/
python src/m1_data_audit.py          # M1: Data quality audit & integrity assertions
python src/run_day2_sql_audit.py     # M3: Cleaning + Q1–Q12 SQL ↔ pandas cross-check
python src/m2_unit_economics.py      # M2: Unit economics, breakeven & charts
python src/m4_experiment_readout.py  # M4: Randomisation, CIs & novelty decay
python src/bonus_analysis.py         # Bonus: Daytime halo DiD & 4-week forecast
python src/build_final_pdf.py        # M6 + Full 7-page executive PDF report
streamlit run app/dashboard.py       # M5: Launch interactive BI dashboard
```

<details>
<summary>Run the full SQL pipeline against a local MySQL 8.0 server</summary>

```powershell
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "<your password>"
python src/run_day2_sql_audit.py --mysql
```

</details>

---

## Repository Structure

```text
zippto-night-owl/
├── app/
│   └── dashboard.py                        # M5 + Bonus 3: Live Streamlit BI dashboard & Ask the Data
├── notebooks/
│   ├── 01_m2_unit_economics.ipynb          # M2: Unit economics notebook
│   └── 02_m4_experiment_readout.ipynb      # M4: Experiment & novelty notebook
├── reports/
│   ├── zippto_night_owl_final_report.pdf   # Complete 7-page Executive PDF (Page 1 = M6 CFO Memo)
│   ├── m6_cfo_memo.md                      # M6: 1-Page CFO Decision Memo
│   ├── m1_data_quality_audit.md / .json    # M1: Data quality audit
│   ├── m2_unit_economics.md / .json        # M2: Margin waterfall, breakeven & refund sensitivity
│   ├── m3_q1_q12_answers.md / .json        # M3: Audited Q1–Q12 answer table & SQL
│   ├── m4_experiment_readout.md / .json    # M4: Randomisation, CIs & novelty decay
│   ├── bonus_analysis.md / .json           # Bonus 1 & 2: Daytime halo DiD & 4-week forecast
│   └── figures/                            # Publication-ready PNG charts embedded in reports
├── sql/
│   ├── 01_schema.sql                       # MySQL 8.0 normalized DDL (raw + clean + calendar_nights)
│   ├── 02_cleaning_pipeline.sql            # Pure MySQL 8.0 CTE cleaning pipeline
│   ├── 03_business_questions_q1_q12.sql    # Audited Q1–Q12 SQL suite
│   └── 04_unit_economics_m2.sql            # M2 unit economics SQL queries
├── src/
│   ├── download_data.py                    # Reproducible v1.1 dataset downloader
│   ├── m1_data_audit.py                    # M1 data profiling & assertions
│   ├── clean_data.py                       # Deterministic cleaning pipeline -> data/clean/
│   ├── run_day2_sql_audit.py               # SQL executor, pandas cross-check & M3 exporter
│   ├── m2_unit_economics.py                # M2 unit economics model & charts
│   ├── m4_experiment_readout.py            # M4 statistical tests, CIs & novelty charts
│   ├── bonus_analysis.py                   # Daytime halo DiD & 4-week demand forecast
│   └── build_final_pdf.py                  # Executive 7-page PDF builder
├── AI_JUDGMENT_LOG.md                      # M7: AI assistance, verification & catches
└── requirements.txt
```

---

## Deliverables Checklist

| Status | Requirement | Artifact |
| :-: | :--- | :--- |
| ✅ | **M1** Data quality audit | [`reports/m1_data_quality_audit.md`](reports/m1_data_quality_audit.md) |
| ✅ | **M2** Unit economics by hour band & city | [`reports/m2_unit_economics.md`](reports/m2_unit_economics.md) · [`01_m2_unit_economics.ipynb`](notebooks/01_m2_unit_economics.ipynb) |
| ✅ | **M3** 12 business questions with SQL | [`reports/m3_q1_q12_answers.md`](reports/m3_q1_q12_answers.md) · [`sql/03_business_questions_q1_q12.sql`](sql/03_business_questions_q1_q12.sql) |
| ✅ | **M4** Experiment readout & novelty decay | [`reports/m4_experiment_readout.md`](reports/m4_experiment_readout.md) · [`02_m4_experiment_readout.ipynb`](notebooks/02_m4_experiment_readout.ipynb) |
| ✅ | **M5** Live BI dashboard with drill-down | [`app/dashboard.py`](app/dashboard.py) |
| ✅ | **M6** 1-Page CFO Memo & Final PDF | [`reports/m6_cfo_memo.md`](reports/m6_cfo_memo.md) · [`reports/zippto_night_owl_final_report.pdf`](reports/zippto_night_owl_final_report.pdf) |
| ✅ | **M7** AI judgment log | [`AI_JUDGMENT_LOG.md`](AI_JUDGMENT_LOG.md) |
| ✅ | **Bonus** Daytime halo, 4-week forecast, Ask the Data | [`reports/bonus_analysis.md`](reports/bonus_analysis.md) · [`app/dashboard.py`](app/dashboard.py) |

---

<div align="center">
<sub>India AI Open, Round 2 · Data Analyst (Build) · Dataset: Zippto Night Owl v1.1</sub>
</div>
