# Data governance portfolio

Hands-on data governance and data quality work by [Nikunj Desai](https://nikunjdesai.uk).

**All materials use public data. No employer or client information is included.**

## Projects

| Folder | What it shows | Data |
|---|---|---|
| [`nyc311-data-quality/`](nyc311-data-quality/) | 15 data quality rules (completeness, validity, uniqueness, consistency, timeliness) run on 50,000 NYC 311 service requests, with a results report, chart and owner drill-down | NYC Open Data, 311 Service Requests |
| [`business-glossary/`](business-glossary/) | A business glossary and data dictionary template for the same dataset, linked to the data quality rules, with a propose / review / approve / publish workflow | NYC Open Data, 311 Service Requests |

## Quick start

```bash
cd nyc311-data-quality
pip install -r requirements.txt
python scripts/fetch_data.py && python scripts/run_checks.py && python scripts/drilldown.py
```

More projects will be added over time.
