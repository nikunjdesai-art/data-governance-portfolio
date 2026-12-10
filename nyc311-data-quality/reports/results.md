# NYC 311 data quality results

- Run time: 2026-12-10 16:23 (America/New_York)
- Rows checked: 50,000
- created_date range in sample: 2026-11-01 00:00 to 2026-11-05 15:36
- Rules: 15  |  Passed: 13  |  Failed: 2

![Pass rates](pass_rates.png)

| ID | Rule | Dimension | Severity | Rows checked | Failures | Pass rate | Threshold | Result |
|---|---|---|---|---:|---:|---:|---:|---|
| DQ-01 | unique_key is present | Completeness | critical | 50,000 | 0 | 100.000% | 100.0% | PASS |
| DQ-02 | unique_key has no duplicates | Uniqueness | critical | 50,000 | 0 | 100.000% | 100.0% | PASS |
| DQ-03 | created_date is present and parses as a timestamp | Completeness | critical | 50,000 | 0 | 100.000% | 100.0% | PASS |
| DQ-04 | borough is one of the five NYC boroughs | Validity | high | 50,000 | 51 | 99.898% | 99.5% | PASS |
| DQ-05 | incident_zip is present | Completeness | medium | 50,000 | 437 | 99.126% | 98.0% | PASS |
| DQ-06 | incident_zip is a 5-digit NYC ZIP (100-104, 110-116 prefixes) | Validity | high | 49,563 | 2 | 99.996% | 99.5% | PASS |
| DQ-07 | latitude and longitude are present | Completeness | medium | 50,000 | 768 | 98.464% | 98.0% | PASS |
| DQ-08 | coordinates fall inside the NYC bounding box | Validity | high | 49,232 | 0 | 100.000% | 99.9% | PASS |
| DQ-09 | status is a recognised lifecycle value | Validity | medium | 50,000 | 5 | 99.990% | 99.9% | PASS |
| DQ-10 | closed_date is on or after created_date | Consistency | high | 45,371 | 16 | 99.965% | 99.9% | PASS |
| DQ-11 | Closed requests have a closed_date | Consistency | high | 50,000 | 0 | 100.000% | 99.9% | PASS |
| DQ-12 | Requests with a closed_date are marked Closed | Consistency | medium | 50,000 | 634 | 98.732% | 99.0% | FAIL |
| DQ-13 | community_board borough matches the borough field | Consistency | medium | 50,000 | 46 | 99.908% | 99.9% | PASS |
| DQ-14 | No created_date or closed_date in the future (as of run time) | Timeliness | high | 50,000 | 0 | 100.000% | 100.0% | PASS |
| DQ-15 | No request is left un-Closed more than 30 days after creation | Timeliness | medium | 50,000 | 5,263 | 89.474% | 95.0% | FAIL |

## By dimension

| Dimension | Rules | Failed |
|---|---:|---:|
| Completeness | 4 | 0 |
| Consistency | 4 | 1 |
| Timeliness | 2 | 1 |
| Uniqueness | 1 | 0 |
| Validity | 4 | 0 |
