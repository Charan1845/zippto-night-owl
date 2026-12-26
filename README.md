<div align="center">

# 🦉 Zippto Night Owl

### Do midnight deliveries burn cash, or build a habit? An audited answer.

*Analysis of Zippto's 00:00–04:00 IST delivery launch across 4 cities, plus its randomised free-delivery experiment*

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![pandas](https://img.shields.io/badge/pandas-2.2-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)

[![Status](https://img.shields.io/badge/status-Complete_(6_of_6)-2ea44f?style=flat-square)](#-roadmap)
[![Q1–Q12](https://img.shields.io/badge/Q1--Q12-SQL_%E2%86%94_pandas_verified-blue?style=flat-square)](reports/m3_q1_q12_answers.md)
[![Data Quality](https://img.shields.io/badge/M1-5_planted_issues_fixed-orange?style=flat-square)](reports/m1_data_quality_audit.md)
[![Unit Economics](https://img.shields.io/badge/M2-Unit_Economics_Complete-8A2BE2?style=flat-square)](reports/m2_unit_economics.md)
[![Experiment](https://img.shields.io/badge/M4-Experiment_Audited-008080?style=flat-square)](reports/m4_experiment_readout.md)
[![Bonus](https://img.shields.io/badge/Bonus-Halo_%2B_Forecast_%2B_Chat-FF4B4B?style=flat-square)](reports/bonus_analysis.md)

**[📄 Final PDF Report](reports/zippto_night_owl_final_report.pdf)** · **[📋 1-Page CFO Memo](reports/m6_cfo_memo.md)** · **[📊 Answer Table](reports/m3_q1_q12_answers.md)** · **[💰 Unit Economics](reports/m2_unit_economics.md)** · **[🧪 Experiment](reports/m4_experiment_readout.md)** · **[✨ Bonus](reports/bonus_analysis.md)** · **[🧠 AI Judgment Log](AI_JUDGMENT_LOG.md)**

</div>

---

## 📌 Table of Contents

- [The Question](#-the-question)
- [Headline Numbers](#-headline-numbers)
- [The 12 Business Questions](#-the-12-business-questions)
- [Data Quality (M1)](#-data-quality-m1)
- [How It Works](#%EF%B8%8F-how-it-works)
- [Quick Start](#-quick-start)
- [Repository Layout](#-repository-layout)
- [Roadmap](#-roadmap)

---

## 🎯 The Question

Zippto, a 10-minute grocery app, launched **midnight-to-4 AM delivery** in **Bengaluru, Mumbai, Gurugram and Hyderabad** 8 weeks ago (16 of 28 dark stores are night-enabled), and **waived the delivery fee for a random half of users**.

<table>
<tr>
<td width="50%" valign="top">

### 💸 The CFO says
> *"Nights burn cash."*

Riders cost **₹58/order** at night vs **₹34** midday, and every night-enabled store carries **₹2,300** of fixed cost per night, with or without orders.

</td>
<td width="50%" valign="top">

### 📈 Growth says
> *"Nights build a habit."*

Night customers come back, and free delivery should pull more people into the habit.

</td>
</tr>
</table>

This repo settles it with cleaned, reproducible data. Every number traces back to a SQL query that is cross-checked against an independent pandas calculation.

---

## 📊 Headline Numbers

<sub>Since launch = orders on or after **28 Sep 2026, 00:00 IST** (weeks 9–16). Delivered orders only, after cleaning.</sub>

| | 🌙 Night <sub>00:00–04:00</sub> | ☀️ Day <sub>04:00–24:00</sub> | What it means |
| :--- | ---: | ---: | :--- |
| **Orders** | 29,343 | 144,383 | Night is **16.89%** of volume |
| **Avg order value** | ₹475.08 | ₹575.30 | Night baskets are **17% smaller** |
| **On-time %** | 80.31% | 66.58% | Night runs on a looser 15-min promise (vs 10-min) |
| **Refund rate** | 2.72% | 1.81% | Night refunds are **+0.91 pp** higher |
| **Contribution margin / order** | 🔴 **−₹21.52** | 🟢 **+₹97.17** | Night loses money in **all 4 cities** |
| **Repeat rate** (2+ night orders) | 85.72% | — | The habit is real |
| **Free-delivery lift** (night orders/user) | +14.85% | — | Raw lift; significance testing is pending (M4) |

> [!IMPORTANT]
> **Final Verdict ([`reports/m6_cfo_memo.md`](reports/m6_cfo_memo.md)):** Keep night delivery selectively — **end free delivery immediately (restore ₹25 fee)**, **trim the 3–4 AM hour** (58% of night losses), and **consolidate Gurugram & Hyderabad from 4 → 2 night stores** (keeping all 4 in Bengaluru & Mumbai, which are already profitable under the ₹25 fee at `+₹10.67` and `+₹4.52/order`). Free-delivery lift decayed from `+36.6%` in Week 9 to `-0.03%` in Week 16 (`p = 0.994`), and DiD confirms no daytime halo (`p = 0.0889`).

---

## ❓ The 12 Business Questions

<details open>
<summary><b>Click to collapse the answer table</b></summary>

<br>

| # | Question | Answer |
| :-: | :--- | :--- |
| 1 | Delivered orders after cleaning (all 16 weeks) | **316,981** |
| 2 | Net GMV by city since launch, ranked | 🥇 Bengaluru ₹3.21 Cr · 🥈 Mumbai ₹2.92 Cr · 🥉 Gurugram ₹1.70 Cr · Hyderabad ₹1.68 Cr |
| 3 | Night share of orders since launch | **16.89%** |
| 4 | AOV, night vs day | Night **₹475.08** · Day **₹575.30** |
| 5 | On-time %, night vs day | Night **80.31%** · Day **66.58%** |
| 6 | Contribution margin per order, night vs day | Night **−₹21.52** · Day **+₹97.17** |
| 7 | Most negative CM per night order | **Hyderabad** (−₹52.14) |
| 8 | Night repeat rate | **85.72%** (7,687 of 8,968) |
| 9 | Refund rate, night vs day | Night **2.72%** · Day **1.81%** |
| 10 | Duplicate order rows removed | **3,702** |
| 11 | Raw rows stamped in UTC | **102,224** |
| 12 | Night orders per assigned user & lift | Free **0.7467** · Control **0.6501** · Lift **+14.85%** |

Exact rupee values and the query behind every answer are in **[`reports/m3_q1_q12_answers.md`](reports/m3_q1_q12_answers.md)**.

</details>

---

## 🔍 Data Quality (M1)

The raw data had five planted problems. Two of them quietly change the night/day split if handled carelessly.

| Issue | Rows affected | Fix |
| :--- | ---: | :--- |
| Duplicate orders | 3,702 | Normalise city + timezone **first**, then dedupe on `order_id` |
| UTC timestamps mixed with IST | 102,224 | Convert `legacy_pos` rows (`…Z`) to IST (+05:30) |
| City spelling variants | 102,359 | Map 13 variants (`Bombay`, `BLR`, `Gurgaon`, `hyderabad␣`…) to 4 cities |
| Test orders | 917 | Drop `is_test = True` (900 left after dedupe) |
| Refunds as negative rows | 10,128 | Move to a `refunds` table, linked by parent `order_id` |

**Cleaning funnel:** `340,249` raw → `336,547` deduped → `335,647` without tests → **`316,981` delivered**

<details>
<summary><b>⚠️ Three traps we caught</b></summary>

<br>

1. **The exact-duplicate trap.** `drop_duplicates()` on full rows finds only **1,133** duplicates. The other **2,569** are the same order logged twice with a different city spelling or a UTC vs IST timestamp. After normalising, all 3,702 pairs agree on every business field.
2. **The midnight boundary.** Converting UTC to IST moves **8,769** delivered orders from day into the night window and **6,715** the other way. Without it, Q3–Q9 are wrong.
3. **The +6 hour refund offset.** Every refund row is stamped exactly 6 hours after its parent order. Filtering refunds by their own timestamp would put **4,303** refunds in the wrong day/night bucket and **33** on the wrong side of launch. All queries attribute refunds through the parent order instead.

</details>

Full audit: **[`reports/m1_data_quality_audit.md`](reports/m1_data_quality_audit.md)**

---

## ⚙️ How It Works

```mermaid
flowchart LR
    A[("📦 Raw dataset<br/>340,249 rows")] --> B["🔍 m1_data_audit.py<br/>profile + assert"]
    A --> C["🧹 clean_data.py<br/>normalise · dedupe · split"]
    C --> D[("🗂️ data/clean/<br/>delivered · refunds · calendar")]
    D --> E["🗄️ SQL Q1–Q12<br/>MySQL 8.0 dialect"]
    D --> F["🐼 pandas<br/>independent recompute"]
    E --> G{"✅ Match?"}
    F --> G
    G -->|yes| H["📊 M3 answer table"]
    B --> I["📝 M1 audit report"]
```

**Margin formula** (from `cost_sheet.json`):

```text
Net revenue          = 22% × (GMV − discount) + delivery fee
Contribution margin  = Net revenue − rider cost (by hour) − ₹7 packaging − night store cost
Night store cost     = ₹2,300 × 16 stores × 56 nights = ₹20.6 lakh, spread over night orders
                       (store-nights with zero orders still count)
```

---

## 🚀 Quick Start

```bash
git clone https://github.com/Charan1845/zippto-night-owl.git
cd zippto-night-owl

python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python src/download_data.py       # fetch the v1.1 dataset into data/raw/
python src/m1_data_audit.py       # M1: data quality audit
python src/run_day2_sql_audit.py  # M3: clean → run Q1–Q12 SQL → verify against pandas
python src/m2_unit_economics.py   # M2: unit economics waterfall, charts & breakeven
python src/m4_experiment_readout.py  # M4: experiment balance, CIs & novelty decay
python src/bonus_analysis.py         # Bonus: daytime halo DiD & 4-week forecast
python src/build_final_pdf.py        # M6 + Full Executive PDF Report
streamlit run app/dashboard.py       # M5: interactive dashboard + Ask-the-Data chat
```

<details>
<summary>Run against a real MySQL 8.0 server</summary>

```powershell
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "<your password>"
python src/run_day2_sql_audit.py --mysql
```

This creates the `zippto_night_owl` database, loads raw orders, runs the pure-SQL cleaning pipeline (`sql/02_cleaning_pipeline.sql`), and verifies all 12 answers again.

</details>

---

## 📁 Repository Layout

```text
zippto-night-owl/
├── sql/
│   ├── 01_schema.sql                      # tables, keys, indexes
│   ├── 02_cleaning_pipeline.sql           # raw → clean, in pure SQL
│   └── 03_business_questions_q1_q12.sql   # the 12 answers
├── src/
│   ├── download_data.py                   # reproducible download
│   ├── m1_data_audit.py                   # M1 audit + integrity assertions
│   ├── clean_data.py                      # cleaning pipeline → data/clean/
│   └── run_day2_sql_audit.py              # runs SQL, cross-checks, writes M3 report
├── reports/                               # M1 audit, M3 answers (md + json)
├── notebooks/                             # M2 / M4 analysis (coming)
├── app/                                   # Streamlit dashboard (coming)
├── data/                                  # raw + clean (gitignored, regenerated)
└── AI_JUDGMENT_LOG.md                     # M7: where AI helped and where it was wrong
```

---

## 🗺️ Roadmap

| | Milestone | Deliverable |
| :-: | :--- | :--- |
| ✅ | **M1** Data quality audit | [`m1_data_quality_audit.md`](reports/m1_data_quality_audit.md) |
| ✅ | **M3** 12 business questions in SQL | [`m3_q1_q12_answers.md`](reports/m3_q1_q12_answers.md) |
| ✅ | **M2** Unit economics by hour band and city | [`m2_unit_economics.md`](reports/m2_unit_economics.md) · [`01_m2_unit_economics.ipynb`](notebooks/01_m2_unit_economics.ipynb) |
| ✅ | **M4** Experiment readout | [`m4_experiment_readout.md`](reports/m4_experiment_readout.md) · [`02_m4_experiment_readout.ipynb`](notebooks/02_m4_experiment_readout.ipynb) |
| ✅ | **M5** Live dashboard | [`app/dashboard.py`](app/dashboard.py) (filters by city / hour band / week / group + drill-down) |
| ✅ | **M6** CFO memo & Final PDF | [`m6_cfo_memo.md`](reports/m6_cfo_memo.md) · [`zippto_night_owl_final_report.pdf`](reports/zippto_night_owl_final_report.pdf) |
| ✅ | **M7** AI judgment log | [`AI_JUDGMENT_LOG.md`](AI_JUDGMENT_LOG.md) |
| ✅ | **Bonus** | [`bonus_analysis.md`](reports/bonus_analysis.md) (daytime halo DiD + 4-week forecast) + Ask-the-Data chat in `app/dashboard.py` |

---

<div align="center">

<sub>Built for the India AI Open, Round 2 · Data Analyst (Build) · Dataset: Zippto Night Owl v1.1</sub>

</div>
