# Lineage Standard

**Coverage.** Every CDE in a regulatory report is traced at column level to its system of origin (POL-04). Lineage is derived from code (SQL) where possible rather than drawn by hand, and published as OpenLineage events.

**Metric.** Lineage coverage = report columns traced to a source column / report columns. Gaps are logged as issues.
