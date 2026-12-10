# Lineage coverage: bank condition and capital report

Run date 2026-12-10 · Call Report period 2026-09-30 · 4,267 reporting banks · 5 dbt models

| Metric | Result |
|---|---|
| Report columns traced to a source column | **18 of 19 (94.7%)** |
| Critical data elements (CDEs) traced to source | 12 of 13 |
| CDEs with at least one automated test | 4 of 13 |
| Report columns with a business description | 19 of 19 |
| Distinct FFIEC source columns (MDRM items) feeding the report | 31 |
| Cross-check: report columns with column lineage in the OpenLineage dbt events | 18 of 19 |

**Not traced to a source column:** `report_date`. `report_date` is set from a run variable, so the lineage
parser correctly finds no source for it. The fix is to read the period from the filing itself, or to record the run variable as a governed input.

## Test results (dbt build)

| Test | Status | Failing rows |
|---|---|---|
| assert_risk_based_ratios_present | pass | 0 |
| assert_components_sum_to_total | pass | 0 |
| assert_leverage_ratio_in_range | warn | 10 |
| not_null_rpt_bank_condition_capital_idrssd | pass | 0 |
| not_null_rpt_bank_condition_capital_tier1_leverage_ratio | pass | 0 |
| assert_balance_sheet_balances | pass | 0 |
| not_null_rpt_bank_condition_capital_total_assets | pass | 0 |
| unique_rpt_bank_condition_capital_idrssd | pass | 0 |

`assert_leverage_ratio_in_range` flags banks whose Tier 1 leverage ratio is above 100%. They are small
trust-focused institutions, so the values may be valid; the rule raises them for steward review rather than correcting them.
1,926 of 4,267 banks use the community bank leverage ratio and do not report risk-based ratios; the CET1 test allows for that.
