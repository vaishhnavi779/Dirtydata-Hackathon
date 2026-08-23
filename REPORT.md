# Executive Operational Analysis Report

## 1. Executive Summary

- **Macro Closure Performance**: Overall case closure times improved at the macro level between 2023 and 2025 across the reconciled dataset ($N = 13,995$), with mean closure duration decreasing by **5.02 days** (from **54.36 days in 2023** to **49.34 days in 2025**).
- **Regional Divergence**: Macro performance figures mask a severe operational bottleneck in **Weybridge**, where mean closure times surged by **+22.02 days (+38.2%)**, while all three other district offices (Ash Hill, Calder Central, and Northgate) achieved double-digit day efficiency gains (11.5–14.6 days reduction).
- **Category Bottlenecks**: Within Weybridge, operational delays are heavily concentrated in **Complex** (+41.96 days) and **Appeal** (+33.74 days) cases.
- **Triage Policy Evaluation**: The efficacy of the 2024 Priority Triage Policy **cannot be historically evaluated** from this dataset because priority levels were **100.0% unrecorded in 2023**, providing zero pre-policy baseline.

---

## 2. Question 1: Case Closure Duration Trends (2023–2025)

- **Mean Closure Duration Trend**: Mean closure time across the agency improved by **-5.02 days** from 2023 to 2025:
  - **2023**: 54.36 days ($N = 4,749$)
  - **2024**: 48.13 days ($N = 5,058$)
  - **2025**: 49.34 days ($N = 4,188$)
- **Median Closure Duration Nuance**: While the mean improved, median closure duration **increased by +5.00 days** (rising from **34.0 days in 2023** to **39.0 days in 2025**). 
  - *Statistical Rationale*: In 2023, the dataset contained extreme high-variance outliers (Standard Deviation: **76.32** in 2023 vs **38.64** in 2025). Clearing multi-year legacy backlogs in 2023 heavily skewed the mean upward. As outlier variance stabilized in 2024–2025, the median accurately reflects a slight rise in typical case processing time.
- **Confidence Level**: **High** ($N = 13,995$ clean closed cases in reconciled dataset).
- **Assumptions**: Analysis incorporates the 2026-01-14 supplementary extract updates, excluding 533 duplicate case pairs and 462 permanently corrupted records with negative durations (`closure_date < intake_date`).

---

## 3. Question 2: Primary Drivers of Operational Drift

- **Regional Bottleneck Identification**: Operational drift is driven almost entirely by the **Weybridge** district office:
  - **Weybridge**: Mean duration increased by **+22.02 days (+38.2%)**, from **57.64 days in 2023** to **79.66 days in 2025**.
  - **Ash Hill**: Mean duration improved by **-14.59 days (-28.1%)** (51.85 days $\rightarrow$ 37.26 days).
  - **Northgate**: Mean duration improved by **-11.94 days (-23.4%)** (51.08 days $\rightarrow$ 39.13 days).
  - **Calder Central**: Mean duration improved by **-11.48 days (-20.6%)** (55.66 days $\rightarrow$ 44.18 days).
- **Category Concentration within Weybridge**:
  - **Complex Cases**: Surged by **+41.96 days** (94.26 days in 2023 $\rightarrow$ 136.22 days in 2025).
  - **Appeal Cases**: Surged by **+33.74 days** (85.72 days in 2023 $\rightarrow$ 119.46 days in 2025).
  - **Review Cases**: Surged by **+31.74 days** (51.15 days in 2023 $\rightarrow$ 82.89 days in 2025).
  - **Standard Cases**: Surged by **+13.92 days** (50.93 days in 2023 $\rightarrow$ 64.85 days in 2025).
  - **Expedited Cases**: Surged by **+8.20 days** (21.71 days in 2023 $\rightarrow$ 29.91 days in 2025).
- **Confidence Level**: **Very High**.
- **Assumptions**: Standardized 40 raw free-text category strings into 5 clean operational buckets (`Standard`, `Complex`, `Expedited`, `Review`, `Appeal`).

---

## 4. Question 3: Efficacy of the 2024 Priority Triage Policy

- **Formal Verdict**: **Unanswerable from the data.**
- **Root Cause**: The `priority` attribute was **100.0% unrecorded in 2023** (4,749 out of 4,749 clean cases; 5,048 out of 5,048 raw primary cases missing). Because priority tracking was only introduced in 2024, there is zero historical baseline to evaluate whether high-priority cases were accelerated relative to pre-triage performance.
- **Requirements to Answer**:
  1. Retrospective casework priority tagging for a representative sample of 2023 cases using audit notes.
  2. Or a controlled phased-rollout trial comparing priority vs non-priority handling rules across districts.
- **Confidence Level**: **100%** (Definitive data limitation).

---

## 5. Strategic Recommendations

1. **Targeted Resource Re-allocation & Triage in Weybridge**: Immediately deploy senior caseworkers and specialized legal/review support to the Weybridge district office to address acute bottlenecks in Complex (+41.96 days) and Appeal (+33.74 days) workloads.
2. **Database Input Constraints & Validation**: Implement mandatory UI validation rules in the case management system to eliminate free-text category entries (restricting input to the 5 standardized buckets) and reject impossible dates (`closure_date < intake_date`).
3. **Continuous Prospective Tracking**: Utilize the clean, fully populated 2025 priority dataset (100% compliance) as a baseline to prospectively track and benchmark high-priority case acceleration going forward.
