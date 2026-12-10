# Critical Data Element (CDE) Standard

**Designation.** A data element is a CDE if it feeds a regulatory or financial report, a risk or capital metric, a reference-data key, or an AI use case where an error would be material. The Data Owner proposes; the Council approves.

**Required metadata per CDE** (checked by POL-01 to POL-04): name, business definition, glossary term, owner role, steward role, system of origin, lineage status, DQ rules, classification.

**Global vs local.** Each CDE is tagged `global` (one definition and rule set everywhere, e.g. identifiers and AI-critical inputs) or `local` (definition fixed, but thresholds or allowed values may vary by region or line of business, with the variation documented).

**Prioritisation.** CDEs are ranked by regulatory impact, number of downstream consumers and use in AI or models; controls are rolled out in that order.
