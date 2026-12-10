# NYC 311 business glossary and data dictionary

A business glossary and data dictionary template, filled in for the public NYC 311 Service Requests dataset.

## AI-assisted extension (finance terms)

[`ai-assist-fibo/`](ai-assist-fibo/) applies the same workflow to 25 finance terms from the regulatory-lineage and reference-data projects. A local open model drafts definitions grounded in FIBO, automatic checks triage them (12 ready for review, 13 flagged), and nothing is approved without a steward decision.

## What's here

| File | What it is |
|---|---|
| [`glossary.csv`](glossary.csv) / [`glossary.md`](glossary.md) | 19 business terms: definition, owner role, steward role, source field, linked data quality rule, sensitivity, status |
| [`data_dictionary.csv`](data_dictionary.csv) / [`data_dictionary.md`](data_dictionary.md) | 18 source fields: business term, type, format or allowed values, nullability, example, rule, sensitivity |

The `dq_rule` column links each term to a rule in [`../nyc311-data-quality/rules/nyc311_rules.yaml`](../nyc311-data-quality/rules/nyc311_rules.yaml), so a definition and the check that enforces it stay together.

Owners and stewards are roles, not people. Sensitivity uses three levels: Public, Internal, Restricted. Address and coordinates are marked Restricted because they can point to a private residence, even though the open dataset publishes them.

## Governance workflow

| Step | Who | What happens | Status |
|---|---|---|---|
| 1. Propose | Anyone | Submits a new term or a change, with the reason and the fields it touches | Proposed |
| 2. Review | Data steward | Checks for duplicates and conflicts, drafts the definition, links source fields and DQ rules, sets sensitivity | In review |
| 3. Approve | Data owner (and governance council for cross-domain terms) | Accepts, rejects or sends back for changes | Approved |
| 4. Publish | Data steward | Releases to the catalog, updates the data dictionary and rules, notes the change in the change log | Approved |

Rules of the road:

- One term, one definition, one owner.
- A term is only Approved when its source field and its DQ rule (where one applies) are linked.
- Changes to an Approved term go through the same four steps.
- Review terms on a set cycle, for example quarterly, and retire terms nobody uses.

## Template columns

To reuse for another domain, keep the columns and replace the rows:

`term_id, term, definition, owner_role, steward_role, source_field, dq_rule, sensitivity, status`
