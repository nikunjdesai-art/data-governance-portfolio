# Governance Automation: policy-as-code and checks in CI

`scripts/check_policy.py` reads the registers and run outputs from the other projects and tests them against the policy statements in [`../governance-policy-operating-model/data-governance-policy.md`](../governance-policy-operating-model/data-governance-policy.md). It exits with an error if a blocking control fails, so it can gate a pull request.

[`.github/workflows/governance-checks.yml`](../.github/workflows/governance-checks.yml) runs every project end to end on each push and weekly: DQ rules and scorecard, lineage build with OpenLineage, data contracts, golden record, model check, then the policy check. *The workflow file is written but has not run on GitHub yet; each step was run locally on 10 Dec 2026.*

## Result (local run of 10 Dec 2026)
10 controls across 8 policy statements · **5 fully compliant** · 86.5% of in-scope items compliant · **0 blocking failures**

| Policy | Control | Result |
|---|---|---|
| POL-01 | CDE has owner and steward roles | 21 of 21 |
| POL-02 | CDE linked to an existing glossary term | 19 of 21 |
| POL-02 | CDE definition steward-approved (FFIEC CDEs) | 0 of 13: AI drafts await review |
| POL-03 | CDE has an automated DQ rule or contract check | 20 of 21 |
| POL-04 | Report CDE traced to system of origin | 12 of 13 |
| POL-05 | Failing rule / contract breach has an owner and escalation | 2 of 2 · 3 of 3 |
| POL-06 | Golden record unique per key | pass |
| POL-07 | No AI-drafted term published without approval | 25 of 25 |
| POL-08 | Report CDE covered by a data contract | 12 of 13 |

Full table: [`reports/policy_compliance.md`](reports/policy_compliance.md).
