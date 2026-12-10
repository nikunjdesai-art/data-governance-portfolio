# Target Operating Model (sample)

A federated model: a small central team sets policy, standards and tooling; domains own their data.

```mermaid
flowchart TB
  C[Data Governance Council<br/>approves policy, CDEs, exceptions] --> L[Data Governance Lead<br/>framework, metrics, escalation]
  L --> D1[Domain: Regulatory reporting<br/>Owner + Stewards]
  L --> D2[Domain: Reference data<br/>Owner + Stewards]
  L --> D3[Domain: Operations data<br/>Owner + Stewards]
  D1 & D2 & D3 --> P[Data Producers<br/>system owners, data contracts]
  D1 & D2 & D3 --> U[Data Consumers<br/>reports, analytics, AI]
```

| Layer | What it covers | Where it lives in this repo |
|---|---|---|
| Policy & standards | POL-01 to POL-08 and five standards | [`../data-governance-policy.md`](../data-governance-policy.md) |
| Roles & RACI | Who is responsible, accountable, consulted, informed | [`raci.csv`](raci.csv) |
| Forums | Council (monthly), domain stewardship huddle (weekly), issue review | this page |
| Processes | CDE designation, rule design, issue management, glossary review | [`stewardship-workflow.md`](stewardship-workflow.md) |
| Data model | How entities and CDEs connect across systems | [`../data-model/`](../data-model/) |
| Tooling | Rules as YAML, dbt tests, GX Core, OpenLineage, catalog metadata | other folders |
| Metrics | Lineage coverage, CDE check coverage, DQ pass rate, open issues by age | [`../../governance-automation/`](../../governance-automation/) |
