# Data quality scorecard

Run 2026-12-10 · 15 rules · overall average pass rate **99.04%** · 13 of 15 rules at or above threshold

## By dimension

| Dimension | Rules | Passed | Avg pass rate | Weakest rule |
|---|---|---|---|---|
| Completeness | 4 | 4 | 99.4% | DQ-07 (98.46%) |
| Consistency | 4 | 3 | 99.65% | DQ-12 (98.73%) |
| Timeliness | 2 | 1 | 94.74% | DQ-15 (89.47%) |
| Uniqueness | 1 | 1 | 100.0% | DQ-02 (100.00%) |
| Validity | 4 | 4 | 99.97% | DQ-04 (99.90%) |

## By critical data element (CDE)

| CDE | Rules | Failing rows | Lowest pass rate | Status |
|---|---|---|---|---|
| unique_key | DQ-01 DQ-02 | 0 | 100.0% | Healthy |
| created_date | DQ-03 DQ-10 DQ-14 DQ-15 | 5,279 | 89.47% | At risk |
| closed_date | DQ-10 DQ-11 DQ-14 | 16 | 99.96% | Healthy |
| status | DQ-09 DQ-12 DQ-15 | 5,902 | 89.47% | At risk |
| borough | DQ-04 DQ-13 | 97 | 99.9% | Healthy |
| community_board | DQ-13 | 46 | 99.91% | Healthy |
| incident_zip | DQ-05 DQ-06 | 439 | 99.13% | Healthy |
| latitude/longitude | DQ-07 | 768 | 98.46% | Healthy |

## Open issues

| Issue | Rule | Failing rows | Breach | Owner | Opened | Target | Age (days) |
|---|---|---|---|---|---|---|---|
| ISS-001 | DQ-07 | 768 | Within threshold, investigate | DOT (largest share, 52%) | 2026-12-10 | 2027-01-09 | 0 |
| ISS-002 | DQ-10 | 16 | Within threshold, investigate | DEP (largest share, 69%) | 2026-12-10 | 2026-12-20 | 0 |
| ISS-003 | DQ-12 | 634 | Below threshold | DOB (largest share, 85%) | 2026-12-10 | 2027-01-09 | 0 |
| ISS-004 | DQ-13 | 46 | Within threshold, investigate | HPD (largest share, 59%) | 2026-12-10 | 2027-01-09 | 0 |
| ISS-005 | DQ-15 | 5,263 | Below threshold | HPD (largest share, 45%) | 2026-12-10 | 2027-01-09 | 0 |

Age is recalculated on every run from the date an issue was first opened; the log keeps that date across runs.
