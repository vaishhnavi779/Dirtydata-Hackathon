# Case Management Data Audit & Turnaround Drift Analysis (2023–2025)

## Overview
This repository contains the end-to-end data audit, programmatic cleaning and reconciliation pipeline, exploratory visualizations, and executive findings for the legacy case management system datasets (15,100 primary records + 4,180 supplementary records). 

The goal of this investigation is to provide evidence-based answers to three core operational questions:
1. Evaluating macro trends in case turnaround duration between 2023 and 2025.
2. Isolating regional and categorical bottlenecks driving operational drift.
3. Critically evaluating the impact of the 2024 triage policy on high-priority cases.

---

## Key Analytical Findings

* **Question 1 (Macro Closure Drift):** Overall mean closure time improved by **-5.02 days** (falling from 54.36 days in 2023 to 49.34 days in 2025 across reconciled clean closed cases, $N = 13,995$). However, median turnaround increased from 34.0 to 39.0 days (+5.00 days) due to extreme high-variance outliers skewing the 2023 baseline (Standard Deviation: 76.32d vs 38.64d).
* **Question 2 (Operational Bottlenecks):** Turnaround degradation is isolated exclusively to **Weybridge district**, where mean closure times increased by **+22.02 days (+38.2%)**, primarily driven by **Complex (+41.96 days)** and **Appeal (+33.74 days)** cases. All other three districts showed double-digit day improvements (Ash Hill: -14.59d, Northgate: -11.94d, Calder Central: -11.48d).
* **Question 3 (2024 Triage Policy Efficacy):** **Unanswerable from the data.** The `priority` field has **100.0% missing values (4,749/4,749 clean cases; 5,048/5,048 raw cases) in 2023**, offering zero pre-intervention baseline to evaluate whether high-priority turnaround times accelerated.

---

## Data Cleaning & Reconciliation Summary

| Issue / Dataset Challenge | Affected Records | Resolution Strategy |
| :--- | :--- | :--- |
| **Supplementary Dataset Reconciliation** | 4,180 supplementary rows (3,400 overlapping) | Ingested 14-Jan-2026 export; mapped schema; treated 2026 extract values as authoritative state for overlapping records. |
| **Case ID Casing Duplicates** | 533 duplicate pairs (1,066 rows) | Normalized string casing to uppercase; retained first unique occurrence (`keep='first'`). |
| **Corrupted Negative Durations** | 558 initial closed rows | Supplementary export resolved 96 cases (94 updated to valid dates $\ge 0$, 2 reverted to null); remaining 462 corrupt cases dropped. |
| **Category Free-Text Aliases** | 40 distinct text variants | Standardized into 5 primary operational categories: `Standard`, `Complex`, `Expedited`, `Review`, `Appeal`. |
| **Unresolved Active Cases** | Open cases (null closure date) | Retained in master dataset inventory but filtered out of historical turnaround calculations. |

---

## Repository Structure

```text
├── pipeline.py                 # End-to-end cleaning and supplementary reconciliation pipeline
├── visualize.py                # Standalone visualization generator
├── audit_supplementary.py      # Reconciliation & diagnostic audit script for supplementary export
├── analysis.py                 # Statistical analysis runner & metric aggregator
├── cleaned_case_data.csv       # Reconciled, audit-ready dataset (N = 13,995)
├── analysis_visualizations.png # 4-panel publication-ready dashboard
├── DECISIONS.md                # Detailed cleaning log, regex mappings, and reconciliation methodology
├── REPORT.md                   # Full executive report and operational recommendations
├── AI-USAGE.md                 # AI disclosure and human verification record
└── README.md                   # Project summary and run instructions
```