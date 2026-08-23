# Data Cleaning Choices & Analytical Assumptions (`DECISIONS.md`)

This document details the operational cleaning choices, taxonomy mappings, data hygiene protocols, and analytical assumptions applied to the case management dataset (`2/data pack/case-export-2023-2025.csv`).

---

## 1. Deduplication Strategy

- **Diagnostic**: 
  - The raw export contains 15,100 total rows. 
  - Data inspection revealed **533 duplicate record pairs (1,066 rows total)**.
  - Duplication occurred due to upstream system export glitches, character casing inconsistencies in case identifiers (e.g., `cc-2023-10494` vs `CC-2023-10494`), whitespace padding, and date string representation differences across system export runs.
- **Decision**:
  - Normalized all case identifiers by trimming whitespace and converting `case_id` strings to uppercase (`df['case_id'].str.strip().str.upper()`).
  - Deduplicated records based on normalized `case_id`, retaining the first occurrence (`keep='first'`).
  - Successfully dropped 533 duplicate records, resulting in 14,567 unique case records.

---

## 2. Temporal Anomalies & Corrupt Records

- **Diagnostic**: 
  - Among closed cases, **558 corrupted records** were identified where `closure_date < intake_date`, producing negative duration values.
  - Root cause investigation indicates an automated export system default glitch that populated unclosed or corrupt records with a fixed default closure date of `July 1, 2024`, causing negative durations for cases opened later in 2024 or 2025.
- **Decision**:
  - Isolated all 558 corrupted negative-duration records (`duration_days < 0`) into a dedicated error DataFrame for audit and system remediation.
  - Excluded these impossible records from all cycle time, duration drift, and operational performance calculations to prevent distortion of baseline metrics.

---

## 3. Taxonomy Standardization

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

## 4. Case Status Handling

- **Diagnostic**: 
  - The dataset includes **796 open cases** (where `status == 'Open'`), which lack closure dates (`closure_date` is null/NaN).
- **Decision**:
  - Retained open cases in the overall case inventory dataset to reflect true active caseload volume.
  - Excluded open cases from closure duration metrics (`duration_days`), ensuring cycle time analytics are strictly computed on valid closed cases (`status == 'Closed'` and `duration_days >= 0`).

---

## 5. Priority Missingness & Analytical Bounds

- **Diagnostic**: 
  - The `priority` field exhibits structural missingness associated with system capability rollouts:
    - **2023**: Priority is **100% missing** (4,861 cases in clean dataset / 5,048 in raw dataset).
    - **2024**: Priority is **partially missing** (785 cases in clean dataset / 808 in raw dataset).
    - **2025**: Priority is **100% populated** (0 missing cases).
- **Decision & Analytical Bounds**:
  - **Rejection of Imputation**: Imputing priority for 2023 cases (e.g., using mode or predictive classification) was explicitly rejected. Priority reflects an operational triage decision introduced during 2024; retroactively imputing 2023 priority bands would inject severe synthetic bias into baseline performance comparisons.
  - **Analytical Bound**: Concluded that Question 3 (evaluating whether the 2024 triage rollout reduced closure times for high-priority cases) cannot be definitively answered with high confidence due to the structural absence of pre-triage (2023) baseline priority labels.
