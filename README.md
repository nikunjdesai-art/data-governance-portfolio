# Data governance portfolio

Hands-on data governance and data quality work by [Nikunj Desai](https://nikunjdesai.uk).

**All materials use public data (NYC Open Data, FFIEC, GLEIF, ISO 10383, FIBO). No employer or client information is included.**

## Projects, in the order banks ask for them

| # | Folder | What it shows | Data |
|---|---|---|---|
| 1 | [`governance-policy-operating-model/`](governance-policy-operating-model/) | Data governance policy and standards, a target operating model with RACI, and a conceptual-to-logical data model checked against real data | All projects below |
| 2 | [`nyc311-data-quality/`](nyc311-data-quality/) | 15 DQ rules on 50,000 requests, a scorecard by dimension and CDE, and an issue log with owners and aging | NYC 311 |
| 2 | [`contract-keeper/`](contract-keeper/) | Data contracts on CDEs at two lineage nodes; 22 checks, breach log and escalation | FFIEC Call Reports |
| 2 | [`reference-data-golden-record/`](reference-data-golden-record/) | Venue golden record with survivorship rules, 1,325 logged breaks and GX Core checks | ISO 10383, GLEIF |
| 3 | [`business-glossary/`](business-glossary/) | Glossary and data dictionary with a steward workflow, plus AI-drafted finance terms grounded in FIBO and held for steward review | NYC 311, FIBO |
| 4 | [`lineage-regulatory-reporting/`](lineage-regulatory-reporting/) | Column-level lineage from FFIEC source items to a regulatory-style report: 18 of 19 columns traced, OpenLineage events | FFIEC Call Reports |
| 4 | [`governance-automation/`](governance-automation/) | Policy-as-code checks over every project and a CI workflow | All projects |

Themes: (1) policy & operating model, (2) data quality rules & scorecards, (3) ownership & stewardship, (4) governance automation.

Tools: Python, SQL, dbt Core, DuckDB, Great Expectations (GX Core), OpenLineage, sqlglot, rdflib, a local open LLM. These are open-source equivalents of the catalog, lineage and DQ constructs used in Collibra and Informatica CDGC.

## Quick start
```bash
pip install -r requirements-all.txt
cd nyc311-data-quality && python scripts/fetch_data.py && python scripts/run_checks.py && python scripts/drilldown.py && python scripts/scorecard.py
```
Each folder's README has its own run steps and results.
