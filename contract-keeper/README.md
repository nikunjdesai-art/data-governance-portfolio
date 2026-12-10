# Contract Keeper: data contracts for CDEs along the lineage

Data contracts placed at two nodes of the [regulatory lineage](../lineage-regulatory-reporting/): the FFIEC source files and the report table. Each contract names the producer, owner, steward, SLA, escalation path and quality checks per CDE; the checks run with GX Core.

**Contracts:** `contracts/*.yaml`, laid out like the Open Data Contract Standard (ODCS v3).

## Results (run of 10 Dec 2026, 4,267 banks)
| | |
|---|---|
| Checks | 22 across 2 contracts: **19 pass, 3 breach** |
| CDEs with an automated check | 4 of 13 before contracts, **12 of 13** after |
| Breaches | CET1 and total capital ratios above 100% at 67 banks; leverage ratio above 100% at 10 banks. Logged in `reports/breach_log.csv` with first contact and escalation path |

**A rule that was tuned:** the first version of "Tier 1 capital is not above total equity + 10%" breached for 1,633 banks. All 1,633 had negative accumulated other comprehensive income (AOCI, MDRM B530), which lowers equity but is excluded from regulatory capital for most banks. Version 2 adds AOCI back and has 0 breaches. That is the kind of root-cause review a contract owner does before escalating.

## Run
Build the lineage project first (`../lineage-regulatory-reporting/run_all.sh`), then:
```bash
python scripts/run_contracts.py
```
