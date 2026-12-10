# Regulatory-reporting lineage (BCBS 239-style)

Column-level lineage from public bank regulatory data to a regulatory-style report, with critical data elements (CDEs) flagged, owners recorded and lineage coverage measured.

**Data:** FFIEC Call Report bulk file for the quarter ending 30 Sep 2026 (public, [FFIEC CDR](https://cdr.ffiec.gov/public/PWS/DownloadBulkData.aspx)): panel of reporters, Schedule RC (balance sheet), RI (income) and RC-R Part I (regulatory capital). 4,267 banks.

## Problem
Banks must trace regulatory-report figures back to their systems of origin (BCBS 239), but lineage is often undocumented or drawn by hand.

## Approach
1. `scripts/fetch_ffiec.py` downloads the bulk file and keeps the four schedules.
2. A dbt Core project on DuckDB builds source -> staging -> report (`rpt_bank_condition_capital`, 19 columns). Staging handles real filing nuances: banks with foreign offices report consolidated `RCFD` items, others report domestic `RCON` items; ratios arrive as text like `12.0487%`.
3. Catalog metadata lives with the models (`models/schema.yml`): descriptions, owner and steward roles, CDE flags, glossary terms, classification. OpenMetadata and DataHub ingest these dbt fields.
4. The official OpenLineage dbt integration (`dbt-ol`) emits OpenLineage events with column lineage to `lineage/openlineage_dbt_events.ndjson`.
5. `scripts/build_lineage.py` independently parses the compiled SQL (sqlglot) to trace every report column to its source MDRM item, writes `lineage/column_lineage.csv`, the CDE register and the coverage report, and draws the diagram.

## Results (run of 10 Dec 2026)
| Metric | Result |
|---|---|
| Report columns traced to a source column | **18 of 19 (94.7%)** |
| CDEs traced to source | 12 of 13 |
| Distinct FFIEC source items feeding the report | 31 |
| Cross-check: columns with column lineage in the OpenLineage dbt events | 18 of 19 |
| dbt tests | 7 pass, 1 warning |

- The untraced column is `report_date`: it comes from a run variable, not the filing. That gap is logged rather than hidden.
- The leverage-ratio range test flags 10 banks above 100%, all trust companies with small balance sheets. They go to steward review instead of being corrected automatically.
- 1,926 banks use the community bank leverage ratio and don't report risk-based ratios; the tests allow for that.

![Lineage](reports/lineage_graph.png)

## Tools and how they map
| Here | Same skill in Collibra / Informatica CDGC |
|---|---|
| dbt `schema.yml` descriptions, owners, CDE flags | Asset attributes, stewardship assignments, CDE designation |
| OpenLineage column lineage | Technical lineage / column-level lineage |
| CDE register + coverage metric | CDE inventory and lineage completeness reporting |

This is open-source tooling (dbt Core, DuckDB, OpenLineage, sqlglot). No OpenMetadata or DataHub server was run for this build, because the build machine has no Docker. The OpenLineage events and dbt metadata are formats both catalogs ingest.

## Run
```bash
pip install -r requirements.txt
./run_all.sh
```
