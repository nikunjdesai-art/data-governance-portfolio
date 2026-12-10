# Data Governance Policy (sample)

*A sample policy written for this portfolio. It is applied to the public-data projects in this repo; it is not any employer's policy.*

## 1. Purpose
Make critical data fit for regulatory reporting, risk analysis and AI use by giving it clear owners, agreed definitions, measured quality and traceable lineage. The principles follow BCBS 239 themes: governance, accuracy and integrity, completeness, timeliness and adaptability.

## 2. Scope
All data used in regulatory, financial and management reporting, reference data (legal entities, venues) and data that feeds AI or models. Critical Data Elements (CDEs) carry the full control set; other data carries the baseline (definition and owner).

## 3. Roles (see [operating model](operating-model/target-operating-model.md))
| Role | Accountable for |
|---|---|
| Data Governance Council | Approving this policy, standards, CDE designation and exceptions |
| Data Governance Lead | Running the framework, metrics and issue escalation |
| Data Owner | The data in a domain: definitions, quality thresholds, access |
| Data Steward | Day-to-day metadata, rule design, issue triage and remediation tracking |
| Data Producer (system owner) | Delivering data that meets its data contract |
| Data Consumer | Using data within its definition; raising issues |

## 4. Policy statements
| ID | Statement | Standard |
|---|---|---|
| POL-01 | Every CDE has a named owner role and steward role. | [CDE standard](standards/cde-standard.md) |
| POL-02 | Every CDE has an approved business definition linked to a glossary term. | [Metadata & glossary](standards/metadata-glossary-standard.md) |
| POL-03 | Every CDE has at least one automated data quality rule with a threshold. | [Data quality](standards/data-quality-standard.md) |
| POL-04 | Every CDE in a regulatory report is traced to its system of origin. | [Lineage](standards/lineage-standard.md) |
| POL-05 | Data quality breaches are logged as issues with an owner, target date and age. | [Data quality](standards/data-quality-standard.md) |
| POL-06 | Reference data has one golden record per key, built with documented survivorship rules. | [Reference data](standards/reference-data-standard.md) |
| POL-07 | AI-drafted metadata is published only after steward approval. | [Metadata & glossary](standards/metadata-glossary-standard.md) |
| POL-08 | Data handed between producer and consumer for a CDE is covered by a data contract. | [Data quality](standards/data-quality-standard.md) |

## 5. Exceptions
Exceptions are requested by the Data Owner, approved by the Council, time-bound (max 6 months) and logged.

## 6. Measurement
Compliance with POL-01 to POL-08 is checked automatically by [`governance-automation/`](../governance-automation/) on every change and reported as a scorecard.
