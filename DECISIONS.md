# Data Cleaning Choices & Analytical Assumptions (`DECISIONS.md`)

This document details the operational cleaning choices, taxonomy mappings, data hygiene protocols, supplementary dataset reconciliation, and analytical assumptions applied to the case management datasets.

---

## 1. Day 2 Surprise Challenge: Supplementary Dataset Reconciliation (14 Jan 2026 Export)

- **Diagnostic & Ingestion**:
  - Ingested the supplementary export file `case-export-supplementary.csv` (extracted 2026-01-14, comprising 4,180 records across 8 columns).
  - Standardized supplementary schema attributes to match the primary schema:
    | Supplementary Column | Primary Target Schema Column |
    | :--- | :--- |
    | `reference` | `case_id` |
    | `office` | `district` |
    | `opened` | `intake_date` |
    | `closed` | `closure_date` |
    | `case_type` | `category` |
    | `band` | `priority` |
    | `worker` | `caseworker_id` |

- **Conflict Resolution Policy**:
  - Identifiers were normalized across both exports using uppercase string formatting (`str.strip().str.upper()`).
  - For **3,400 overlapping case IDs**, the values from the newer 2026-01-14 extract were treated as the **authoritative state of truth**, updating primary fields with corrected closure dates, status, and assignment details.
  - Non-overlapping records (11,167 primary-only and 780 supplementary-only cases) were merged to form a complete combined case universe of **15,347 unique cases**.

- **Anomaly Resolution & Corrupt Record Drops**:
  - In the initial primary export, **558 records** exhibited corrupted negative turnaround durations (`closure_date < intake_date`) due to an automated system default setting closure dates to `July 1, 2024`.
  - The supplementary export corrected **96 of these records** (94 updated to valid dates $\ge 0$ days; 2 reverted to null/open status).
  - The remaining **462 permanently corrupted negative-duration records** were dropped from final cycle time calculations.

- **2023 Priority Data Un-imputability**:
  - Audit confirmed that `priority` (`band`) is **100.0% missing for 2023 cases** across both exports (674/674 in supplementary; 5,048/5,048 in primary raw).
  - Priority data remains structurally un-imputable, reaffirming that Question 3 cannot be answered empirically.

---

## 2. Deduplication Strategy

- **Diagnostic**: 
  - The raw primary export contains 15,100 total rows. 
  - Data inspection revealed **533 duplicate record pairs (1,066 rows total)**.
  - Duplication occurred due to upstream system export glitches, character casing inconsistencies in case identifiers (e.g., `cc-2023-10494` vs `CC-2023-10494`), whitespace padding, and date string representation differences across system export runs.
- **Decision**:
  - Normalized all case identifiers by trimming whitespace and converting `case_id` strings to uppercase (`df['case_id'].str.strip().str.upper()`).
  - Deduplicated primary records based on normalized `case_id`, retaining the first occurrence (`keep='first'`).
  - Successfully dropped 533 duplicate records, resulting in 14,567 unique primary case records prior to supplementary reconciliation.

---

## 3. Temporal Anomalies & Corrupt Records

- **Diagnostic**: 
  - Among closed cases in the primary export, 558 corrupted records were identified where `closure_date < intake_date`, producing negative duration values.
  - Root cause investigation indicates an automated export system default glitch that populated unclosed or corrupt records with a fixed default closure date of `July 1, 2024`, causing negative durations for cases opened later in 2024 or 2025.
- **Decision**:
  - Reconciled with the 2026-01-14 supplementary export, which resolved 96 of these anomalies.
  - Excluded the remaining 462 permanently corrupted records (`duration_days < 0`) from cycle time, duration drift, and operational performance calculations to prevent distortion of baseline metrics.

---

## 4. Taxonomy Standardization

- **Diagnostic**: 
  - The raw `category` field contained **40 uncontrolled free-text variations** caused by manual caseworker entry, historical migration artifacts, and lack of UI validation rules.
- **Decision**:
  - Consolidated all 40 raw string variations into **5 standardized operational buckets**: `'Standard'`, `'Complex'`, `'Expedited'`, `'Review'`, and `'Appeal'`.
  - Applied the following keyword rule mapping:

| Standardized Bucket | Rule / Keyword Substring Match | Raw Category Input Examples |
| :--- | :--- | :--- |
| **Standard** | `['std', 'standard', 'routine', 'normal']` | `Standard`, `standard`, `STANDARD`, `Std.`, `std`, `routine`, `normal`, `Standard case`, `standard - no issues` |
| **Complex** | `['cmplx', 'complex', 'multi-agency', 'multi agency', 'complicated']` | `Complex`, `complex`, `COMPLEX`, `cmplx`, `complex case`, `complicated`, `multi-agency`, `Complex - multi agency`, `Complex (referred)` |
| **Expedited** | `['exp', 'rush', 'fast track', 'urgent']` | `Expedited`, `expedited`, `exp`, `expedite`, `rush`, `fast track`, `URGENT`, `Expedited - urgent` |
| **Review** | `['rev', 'review', 'annual']` | `Review`, `review`, `REVIEW`, `rev`, `Annual review`, `12 month review`, `periodic review` |
| **Appeal** | `['app', 'appeal', 'panel']` | `Appeal`, `appeal`, `APPEAL`, `appeals`, `app`, `Appeal - panel`, `panel appeal` |

---

## 5. Case Status Handling

- **Diagnostic**: 
  - Across the reconciled dataset, open cases (where `status == 'Open'`) lack closure dates (`closure_date` is null/NaN).
- **Decision**:
  - Retained open cases in the overall case inventory dataset to reflect true active caseload volume.
  - Excluded open cases from closure duration metrics (`duration_days`), ensuring cycle time analytics are strictly computed on valid closed cases ($N = 13,995$, `status == 'Closed'` and `duration_days >= 0`).

---

## 6. Priority Missingness & Analytical Bounds

- **Diagnostic**: 
  - The `priority` field exhibits structural missingness associated with system capability rollouts:
    - **2023**: Priority is **100.0% missing** (4,749/4,749 clean cases; 5,048/5,048 raw cases).
    - **2024**: Priority is **partially missing** (16.3% missing in clean dataset; 16.0% in raw primary export).
    - **2025**: Priority is **100.0% populated** (0 missing cases).
- **Decision & Analytical Bounds**:
  - **Rejection of Imputation**: Imputing priority for 2023 cases (e.g., using mode or predictive classification) was explicitly rejected. Priority reflects an operational triage decision introduced during 2024; retroactively imputing 2023 priority bands would inject severe synthetic bias into baseline performance comparisons.
  - **Analytical Bound**: Concluded that Question 3 (evaluating whether the 2024 triage rollout reduced closure times for high-priority cases) cannot be definitively answered with high confidence due to the structural absence of pre-triage (2023) baseline priority labels.
