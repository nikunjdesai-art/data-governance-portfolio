# Stewardship workflow

```mermaid
flowchart LR
  A[Propose term or CDE] --> B[Steward drafts definition<br/>AI draft allowed]
  B --> C{Automatic checks<br/>grounding, length,<br/>no new numbers}
  C -- fail --> B
  C -- pass --> D[Owner review]
  D -- edit/reject --> B
  D -- approve --> E[Publish to glossary / catalog]
  E --> F[Attach DQ rules + lineage]
  F --> G[Monitor scorecard; open issues on breach]
```

Decisions are recorded with reviewer, date and reason (see `business-glossary/ai-assist-fibo/output/steward_review_log.csv`).
