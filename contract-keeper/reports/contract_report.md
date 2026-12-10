# Contract run 2026-12-10

2 contracts · 22 checks · **19 passed, 3 breached** · CDEs with an automated check: 4 of 13 before contracts, **12 of 13** after

| Contract | Check | CDE | Severity | Rows checked | Failing | Result |
|---|---|---|---|---|---|---|
| ffiec-call-report-source | IDRSSD present | idrssd | critical | 4,267 | 0 | pass |
| ffiec-call-report-source | IDRSSD unique | idrssd | critical | 4,267 | 0 | pass |
| ffiec-call-report-source | Total assets column delivered (domestic) | total_assets | critical | 4,267 | 0 | pass |
| ffiec-call-report-source | Total deposits column delivered (domestic) | total_deposits | critical | 4,267 | 0 | pass |
| ffiec-call-report-source | Every reporter in the panel has a balance sheet row | idrssd | high | 4,267 | 0 | pass |
| ffiec-call-report-source | Leverage ratio text is a percentage | tier1_leverage_ratio | high | 4,186 | 0 | pass |
| ffiec-call-report-source | CBLR election flag is 0 or 1 | cet1_ratio | medium | 4,267 | 0 | pass |
| rpt-bank-condition-capital | One row per bank | idrssd | critical | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Report date is the contracted quarter end | report_date | critical | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Total assets present | total_assets | critical | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Total assets positive | total_assets | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Net loans within total assets | net_loans_and_leases | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Deposits within total liabilities | total_deposits | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Total deposits present | total_deposits | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Total equity capital present | total_equity_capital | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Net income present | net_income_ytd | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Tier 1 capital present | tier1_capital | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Tier 1 capital not above equity excl. AOCI plus 10% | tier1_capital | medium | 4,267 | 0 | pass |
| rpt-bank-condition-capital | CET1 ratio between 0 and 100% (where reported) | cet1_ratio | medium | 2,341 | 67 | **breach** |
| rpt-bank-condition-capital | Total capital ratio between 0 and 100% (where reported) | total_risk_based_capital_ratio | medium | 2,341 | 67 | **breach** |
| rpt-bank-condition-capital | RWA reported unless the bank uses the CBLR | risk_weighted_assets | high | 4,267 | 0 | pass |
| rpt-bank-condition-capital | Leverage ratio between 0 and 100% | tier1_leverage_ratio | medium | 4,267 | 10 | **breach** |

## Breaches and escalation

| Breach | Check | Failing rows | First contact | Escalates to |
|---|---|---|---|---|
| BR-001 | CET1 ratio between 0 and 100% (where reported) | 67 | Finance Data Steward (role) | Regulatory Reporting Lead (role) -> Data Governance Council |
| BR-002 | Total capital ratio between 0 and 100% (where reported) | 67 | Finance Data Steward (role) | Regulatory Reporting Lead (role) -> Data Governance Council |
| BR-003 | Leverage ratio between 0 and 100% | 10 | Finance Data Steward (role) | Regulatory Reporting Lead (role) -> Data Governance Council |
