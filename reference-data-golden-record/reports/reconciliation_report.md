# Trading-venue golden record: reconciliation report

Fetched 2026-12-10 · ISO 10383 MIC list (2,893 rows, 2,313 active) · GLEIF MIC-to-LEI file LEI-MIC-20261116.zip (1,021 pairs) · 1,077 GLEIF LEI records

## LEI reconciliation (ISO 10383 vs GLEIF mapping), active MICs

| Outcome | MICs |
|---|---|
| both agree | 1,021 |
| conflict resolved by rule | 0 |
| ISO only | 875 |
| GLEIF mapping only | 0 |
| none | 417 |

Golden records: **2,313**, of which 1,896 carry a surviving LEI.

## Breaks log summary

| Break type | Severity | Count |
|---|---|---|
| LEI_MISSING_IN_MAPPING | low | 875 |
| NAME_MISMATCH | low | 154 |
| COUNTRY_MISMATCH | low | 105 |
| LEI_LAPSED | medium | 101 |
| LEI_INACTIVE_ENTITY | high | 90 |

Total open breaks: **1,325** (full log: `output/breaks_log.csv`, each with owner role and proposed action).

## Data quality checks on the golden record (GX Core)

| Check | Dimension | Result | Failing rows | Pass rate |
|---|---|---|---|---|
| MIC is unique | Uniqueness | pass | 0 | 100.0% |
| MIC is 4 alphanumeric characters | Validity | pass | 0 | 100.0% |
| Operating MIC exists in the record set | Consistency | pass | 0 | 100.0% |
| Venue country is a 2-letter code | Validity | pass | 0 | 100.0% |
| LEI format (where present) | Validity | pass | 0 | 100.0% |
| LEI populated | Completeness | fail | 417 | 81.97% |
| Legal entity name populated | Completeness | pass | 0 | 100.0% |
| Surviving LEI is ISSUED (where present) | Currency | fail | 191 | 89.93% |

LEIs failing the ISO 17442 check digits: 0. MICs mapped to more than one LEI in the GLEIF file: 0.
