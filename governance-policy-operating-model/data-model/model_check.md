# Logical model check

7 entities · 36 logical attributes · **36 of 36** map to an existing physical column · 8 relationships

| Relationship check (on the real data) | Result |
|---|---|
| Every Financial Position row has a Reporting Institution | pass |
| Venue LEIs found in GLEIF Legal Entity records | 982 of 982 |
| Segment venues whose operating MIC exists | 2,313 of 2,313 |
| CDEs whose glossary term exists in the glossary | 11 of 13 |
| CDEs that are attributes of Financial or Capital Position | 11 of 13 |

CDE glossary terms not yet in the glossary: CET1 Ratio, Total Capital Ratio.
Known gap: the Call Report panel carries no LEI, so Reporting Institution -> Legal Entity cannot be joined from these sources.
