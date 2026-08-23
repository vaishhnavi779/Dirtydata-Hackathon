# Case Management Data Audit & Turnaround Drift Analysis (2023–2025)

## Overview
This repository contains the end-to-end data audit, programmatic cleaning pipeline, exploratory visualizations, and executive findings for the legacy case management system dataset (15,100 records). 

The goal of this investigation is to provide evidence-based answers to three core operational questions:
1. Evaluating macro trends in case turnaround duration between 2023 and 2025.
2. Isolating regional and categorical bottlenecks driving operational drift.
3. Critically evaluating the impact of the 2024 triage policy on high-priority cases.

---

## Key Analytical Findings

* **Question 1 (Macro Closure Drift):** Overall mean closure time improved by **6.57 days** (falling from 55.53 days in 2023 to 48.96 days in 2025). However, median turnaround increased slightly from 34.0 to 38.0 days due to extreme high-variance outliers skewing the 2023 baseline.
* **Question 2 (Operational Bottlenecks):** Turnaround degradation is isolated exclusively to **Weybridge district**, where mean closure times increased by **+21.69 days (+36.4%)**, primarily driven by **Complex (+49.55 days)** and **Appeal (+36.65 days)** cases. All other three districts showed double-digit day improvements.
* **Question 3 (2024 Triage Policy Efficacy):** **Unanswerable from the data.** The `priority` field has **100% missing values (4,861/4,861 cases) in 2023**, offering zero pre-intervention baseline to evaluate whether high-priority turnaround times accelerated.

---

## Data Cleaning & Transformation Summary

| Issue Identified | Affected Records | Resolution Strategy |
| :--- | :--- | :--- |
| **Case ID Casing Duplicates** | 533 duplicate pairs (1,066 rows) | Normalized string casing to uppercase; retained first unique occurrence (`keep='first'`). |
| **Corrupted Negative Durations** | 558 closed rows | Isolated records where `closure_date < intake_date` (system export defaults to `July 1, 2024`). |
| **Category Free-Text Aliases** | 40 distinct text variants | Standardized into 5 primary operational categories: `Standard`, `Complex`, `Expedited`, `Review`, `Appeal`. |
| **Unresolved Active Cases** | 796 open rows | Retained in master dataset but filtered out of historical turnaround calculations. |

---

## Repository Structure

```text
├── pipeline.py                 # End-to-end cleaning and deduplication pipeline
├── visualize.py                # Standalone visualization generator
├── cleaned_case_data.csv       # Processed, audit-ready dataset (N = 13,238)
├── analysis_visualizations.png # 4-panel publication-ready dashboard
├── DECISIONS.md                # Detailed cleaning log, regex mappings, and methodology
├── REPORT.md                   # Full executive report and operational recommendations
├── AI-USAGE.md                 # AI disclosure and human verification record
└── README.md                   # Project summary and run instructions