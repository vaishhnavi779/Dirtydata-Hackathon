# AI Usage Disclosure

## 1. Summary of AI Collaboration
This project was led and directed through hands-on human exploratory analysis, with Gemini serving as a supporting co-pilot for code scaffolding, syntax structuring, supplementary dataset reconciliation, and report drafting. All core analytical conclusions, anomaly discoveries, reconciliation policies, and strategic decisions were directed and validated manually.

## 2. Where AI Was Leveraged
- **Code Scaffolding & Syntax:** Gemini helped draft initial boilerplate logic for mixed-date parsing, regex-based category normalization, supplementary schema mapping, and multi-panel Matplotlib/Seaborn visualization setups.
- **Workflow Efficiency & Reconciliation:** Used conversational querying with Gemini to rapidly construct data-profiling scripts (`audit_supplementary.py`), test schema reconciliation rules, and audit edge cases across string formatting and casing variations.
- **Documentation Scaffolding:** Used Gemini to help structure clean Markdown templates for decision logs, reconciliation audits, and executive reports, populating them with our verified calculation metrics.

## 3. Human Oversight & Critical Analytical Decisions
- **Anomaly Detection & Reconciliation Audit:** Every dataset anomaly—including the initial 533 duplicate case pairs, the 558 negative turnaround records, and the 96 fixed cases in the 2026-01-14 supplementary extract—was discovered, verified, and reconciled through deliberate manual review.
- **Authoritative State Resolution:** Established the human decision policy to treat the 2026-01-14 supplementary extract as authoritative for overlapping records ($N = 3,400$), while dropping the remaining 462 permanently corrupt negative-duration records to produce the final clean dataset ($N = 13,995$).
- **Identifying the Question 3 Data Trap:** The human analyst recognized that Question 3 cannot be answered due to 100.0% missing priority records in 2023 across both system exports (4,749/4,749 clean cases; 5,048/5,048 raw primary cases; 674/674 supplementary cases). Rather than allowing automated tools to impute missing baseline figures, the conscious analytical decision was made to formally reject the question based on data limitations.
- **Final Metrics Validation:** All aggregations, district-level pivots, category breakdowns, and year-over-year percentage variances were independently checked against the reconciled dataset before finalizing the report.
