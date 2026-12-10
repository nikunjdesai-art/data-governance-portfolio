# Reference-data golden record (LEI / MIC)

A trading-venue golden record built from three public reference sources, with survivorship rules, a breaks log and data quality checks.

**Sources:** ISO 10383 Market Identifier Codes (2,893 rows, 2,313 active), the GLEIF MIC-to-LEI relationship file (1,021 pairs, Nov 2026) and 1,077 GLEIF LEI records from the public GLEIF API. Fetched 10 Dec 2026.

## Problem
Entity and venue reference data arrives from several sources with conflicting or stale values, which causes downstream reporting breaks.

## Approach
1. `scripts/fetch_data.py` downloads the MIC list and the mapping file, then pulls every referenced LEI from the GLEIF API.
2. `rules/survivorship.yaml` sets which source wins for each attribute: ISO for venue attributes, GLEIF for legal-entity attributes, and a written rule for LEI conflicts.
3. `scripts/build_golden_record.py` matches, applies survivorship, logs breaks with type, severity, owner role and proposed action, and validates the output with GX Core. It also verifies LEI check digits (ISO 17442).

## Results
| | |
|---|---|
| Golden records (active MICs) | **2,313**; 1,896 carry a surviving LEI |
| LEI reconciliation | 1,021 agree in both sources · 875 only in ISO · 417 in neither · 0 conflicts |
| Open breaks | **1,325**: 875 missing from the GLEIF mapping, 154 name mismatches, 105 country differences, 101 lapsed LEIs, 90 retired or duplicate LEIs |
| GX Core checks | 6 of 8 pass. LEI populated 81.97%; surviving LEI ISSUED 89.93% |
| LEIs failing check digits | 0 |

Every MIC present in both sources carries the same LEI, so the GLEIF mapping and ISO agree wherever they overlap; the gaps are coverage and staleness, not conflicts. Name matching also checks GLEIF transliterated names, so non-Latin legal names aren't false breaks.

Full outputs: `output/venue_golden_record.csv`, `output/breaks_log.csv`, `reports/reconciliation_report.md`.

Licensed vendor data (Bloomberg, LSEG) isn't used. The same reconciliation pattern applies to vendor feeds.

## Run
```bash
pip install -r requirements.txt
python scripts/fetch_data.py && python scripts/build_golden_record.py
```
