# AI Usage Disclosure

## 1. Summary of AI Collaboration
This project was led and directed through hands-on human exploratory analysis, with Gemini serving as a supporting co-pilot for code scaffolding, syntax structuring, and report drafting. All core analytical conclusions, anomaly discoveries, and strategic decisions were directed and validated manually.

## 2. Where AI Was Leveraged
- **Code Scaffolding & Syntax:** Gemini helped draft initial boilerplate logic for mixed-date parsing, regex-based category normalization, and multi-panel Matplotlib/Seaborn visualization setups.
- **Workflow Efficiency:** Used conversational querying with Gemini to rapidly test data-profiling scripts and verify edge cases across string formatting and casing variations.
- **Documentation Scaffolding:** Used Gemini to help structure clean Markdown templates for the decision logs and executive reports, populating them with our verified calculation metrics.

## 3. Human Oversight & Critical Analytical Decisions
- **Anomaly Detection & Verification:** Every dataset anomaly—including the 533 duplicate case pairs and 558 impossible negative turnaround records—was discovered, verified, and reconciled through deliberate manual review.
- **Identifying the Question 3 Data Trap:** The human analyst recognized that Question 3 cannot be answered due to 100% missing priority records in 2023. Rather than allowing automated tools to impute missing baseline figures, the conscious analytical decision was made to formally reject the question based on data limitations.
- **Final Metrics Validation:** All aggregations, district-level pivots, and year-over-year percentage variances were independently checked against the processed dataset before finalizing the report.
