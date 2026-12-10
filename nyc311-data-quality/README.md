# NYC 311 data quality checks

A rule-based data quality assessment of a public dataset: NYC 311 Service Requests from NYC Open Data.

## Problem

311 data feeds city performance reporting: how many requests come in, where, and how fast agencies close them. If dates are out of order, statuses contradict closure dates, or locations are missing, those reports are wrong. This project defines what "good" looks like for the data, measures it, and points to where the fixes belong.

## Approach

1. **Sample.** `scripts/fetch_data.py` pulls the first 50,000 service requests created on or after 1 Nov 2026 from the Socrata API (dataset `erm2-nwe9`). That covers 1 Nov 00:00 to 5 Nov 15:36, New York time.
2. **Rules as configuration.** 15 rules in [`rules/nyc311_rules.yaml`](rules/nyc311_rules.yaml), each with a dimension, a severity and a pass threshold:
   - Completeness (4), Validity (4), Consistency (4), Timeliness (2), Uniqueness (1)
3. **Run.** `scripts/run_checks.py` evaluates every rule with pandas and writes [`reports/results.md`](reports/results.md), `results.csv` and a chart.
4. **Drill down.** `scripts/drilldown.py` breaks each failing rule down by responding agency ([`reports/drilldown.md`](reports/drilldown.md)), which is where ownership of a fix sits.

## How to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/fetch_data.py          # writes data/nyc311_sample.csv (git-ignored)
python scripts/run_checks.py          # writes reports/
python scripts/drilldown.py
python scripts/scorecard.py          # CDE register, scorecard, issue log
```

The dataset is live and statuses change as agencies update requests, so a later run will give slightly different numbers. Timeliness rules use the run time.

## Findings (run of 10 Dec 2026, 50,000 rows)

![Failing rows per rule](reports/pass_rates.png)

**13 of 15 rules passed their thresholds; 2 failed.**

| Finding | Rule | Result |
|---|---|---|
| Requests not Closed more than 30 days after creation | DQ-15 | 5,263 rows (10.53%). HPD accounts for 2,367 (45%). |
| Closure date recorded but status not Closed | DQ-12 | 634 rows (1.27%). DOB accounts for 536 (85%). |
| Missing latitude/longitude | DQ-07 | 768 rows (1.54%). DOT accounts for 399 (52%). Within threshold. |
| Missing incident ZIP | DQ-05 | 437 rows (0.87%). Within threshold. |
| Borough "Unspecified" | DQ-04 | 51 rows (0.10%). |
| Community board borough differs from borough | DQ-13 | 46 rows, all `08 BRONX` recorded with borough `MANHATTAN`. |
| Closed before created | DQ-10 | 16 rows. 14 are under 30 minutes apart; 2 are about 70 days apart. |
| Non-NYC ZIP | DQ-06 | 2 rows. |
| Unique key, created date, future dates, Closed without closed_date | DQ-01/02/03/11/14 | 0 failures. |

## Extension: CDE register, scorecard and issue log

`scripts/scorecard.py` turns the rule results into governance artifacts:

- [`governance/cde_register.csv`](governance/cde_register.csv): 8 critical data elements, each with a glossary term, owner and steward roles, rules and status. 2 are **At risk** (`created_date` and `status`, because of DQ-15 and DQ-12).
- [`reports/scorecard.md`](reports/scorecard.md): pass rates by dimension and by CDE. Overall average pass rate 99.04%; Timeliness is weakest at 94.74%.
- [`governance/issue_log.csv`](governance/issue_log.csv): 5 issues (2 below threshold, 3 to investigate), each with the agency holding the largest share, severity, target date and age. The log keeps each issue's opened date across runs so aging builds up.

## What a data quality lead would do next

- **Take DQ-12 to its owner.** 85% of the status/closure contradictions sit with one agency, so it is one conversation, not a citywide fix. Agree which field is the truth and correct the status or closure logic at the source.
- **Report the backlog separately from data defects.** DQ-15 may reflect real unresolved work rather than bad data. Publish it as an operational KPI by agency, and confirm with each agency whether the statuses are current.
- **Triage DQ-10 by gap size.** Gaps of seconds to minutes suggest a timestamp precision or clock issue. The two 70-day gaps need record-level investigation.
- **Confirm DQ-13 before calling it a defect.** All 46 rows share one board/borough pair, which points to a boundary rule rather than random error. Document it as a known exception if confirmed, and tune the rule.
- **Make missing locations a tracked KPI.** Missing coordinates block mapping and neighborhood reporting; set a target with the agencies that contribute most.
- **Automate.** Run the rules on a schedule, trend pass rates over time, and alert owners when a rule drops below threshold.

## Files

```
rules/nyc311_rules.yaml   15 rules: dimension, severity, threshold
scripts/fetch_data.py     downloads the sample (raw data is not committed)
scripts/run_checks.py     runs the rules, writes reports/
scripts/drilldown.py      breaks failures down by agency
reports/                  results.md, results.csv, drilldown.md, pass_rates.png
```

Field definitions and owners are in the [business glossary](../business-glossary/).

Data: NYC Open Data, 311 Service Requests from 2010 to Present, https://data.cityofnewyork.us/d/erm2-nwe9
