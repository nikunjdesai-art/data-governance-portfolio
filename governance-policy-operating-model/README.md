# Data Governance Policy & Standards, Target Operating Model and Data Model

A sample governance framework applied to the public-data projects in this repo. It covers the policy, the standards behind it, who does what, and how the data connects.

| Piece | File |
|---|---|
| Policy: 8 statements (POL-01 to POL-08) with scope, roles and exceptions | [`data-governance-policy.md`](data-governance-policy.md) |
| Standards: CDE, data quality, metadata & glossary, lineage, reference data | [`standards/`](standards/) |
| Target operating model (federated) with forums and layers | [`operating-model/target-operating-model.md`](operating-model/target-operating-model.md) |
| RACI: 12 activities × 6 roles | [`operating-model/raci.csv`](operating-model/raci.csv) |
| Stewardship workflow | [`operating-model/stewardship-workflow.md`](operating-model/stewardship-workflow.md) |
| Conceptual-to-logical data model for regulatory and reference data | [`data-model/logical_model.yaml`](data-model/logical_model.yaml) |

## Data model: checked against the real data
`scripts/check_model.py` maps every logical attribute to a physical column in the other projects and tests the relationships on the data (run of 10 Dec 2026):

- 7 entities, 36 logical attributes: **36 of 36** map to an existing column; 8 relationships.
- Every Financial Position row joins to a Reporting Institution; all 2,313 venues roll up to an operating MIC; all 982 distinct venue LEIs resolve to a GLEIF record.
- 11 of 13 report CDEs link to a glossary term. The two misses are a naming mismatch ("CET1 Ratio" vs "Common Equity Tier 1 Ratio"; "Total Capital Ratio"), which is exactly what a steward would fix.
- Known gap: the Call Report panel has no LEI, so banks can't be joined to legal entities from these sources.

![Logical model](data-model/logical_model.png)

Compliance with the policy is measured automatically in [`../governance-automation/`](../governance-automation/).
