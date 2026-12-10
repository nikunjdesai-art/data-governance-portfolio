# Data Quality Standard

**Dimensions.** Completeness, validity, uniqueness, consistency, timeliness/currency, accuracy (reconciliation).

**Rules.** Each rule has an ID, dimension, CDE, severity (critical / high / medium) and a pass threshold, and is stored as configuration (YAML) so it is versioned and reviewable.

**Scorecards.** Pass rates are reported by dimension and by CDE each run. A CDE is *At risk* when any of its rules is below threshold.

**Issues (POL-05).** Every breach opens an issue with an owner, severity, opened date, target date (critical 5 days, high 10, medium 30) and age. Escalation: Steward -> Data Owner -> Council.

**Data contracts (POL-08).** Producer-to-consumer hand-offs for CDEs carry a contract: schema, quality checks, owner, SLA and escalation path.
