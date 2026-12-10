# AI-drafted glossary terms with steward review (FIBO)

Extends the business glossary to finance terms used in this repo. A local open model drafts definitions grounded in FIBO; automatic checks triage the drafts; a human steward decides.

## Steps
1. **Index FIBO** (`scripts/build_fibo_index.py`): 5,033 FIBO concepts with labels and definitions (EDM Council FIBO, commit 33a92cd, Oct 2026).
2. **Candidates** (`inputs/term_candidates.yaml`): 25 terms taken from the fields of the lineage and golden-record projects.
3. **Ground** each term in FIBO by exact label, alias or fuzzy match (≥ 0.85).
4. **Draft** one-sentence definitions with Qwen2.5-1.5B-Instruct, run locally with greedy decoding. No paid API. Raw output and the tidied draft are both kept.
5. **Check** automatically: grounding found, word overlap with the FIBO definition, length, no new numbers, not circular.
6. **Package** a steward review log (decision, final definition, reviewer, date, reason) and OpenMetadata glossary-term payloads with status `Draft`.

## Results (run of 10 Dec 2026)
| | |
|---|---|
| Terms drafted | 25 (about 4 seconds each on CPU) |
| Grounded in a FIBO concept | 19 |
| Passed automatic checks, ready for steward review | **12** |
| Flagged for rework | 13 (6 ungrounded, 7 low overlap with FIBO) |
| Steward-approved | **0, review pending** |

The checks catch real problems. For example, the model defined a business registry as maintained "by banks", which FIBO does not say; the low-overlap check flagged it. Nothing is published until a steward approves it.

Files: `output/glossary_drafts.csv`, `output/steward_review_log.csv`, `output/openmetadata_glossary_terms.json`.

## Run
```bash
pip install rdflib pyyaml torch transformers
git clone --depth 1 https://github.com/edmcouncil/fibo.git /tmp/fibo
python scripts/build_fibo_index.py /tmp/fibo
python scripts/pipeline.py
```
