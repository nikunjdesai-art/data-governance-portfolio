# Drill-down of failing rows by agency

## DQ-12 closed_date present but status not Closed (634 rows)

| Agency | Rows | Share |
|---|---:|---:|
| DOB | 536 | 85% |
| DEP | 71 | 11% |
| DOT | 24 | 4% |
| HPD | 1 | 0% |
| DSNY | 1 | 0% |

## DQ-15 not Closed more than 30 days after creation (5,263 rows)

| Agency | Rows | Share |
|---|---:|---:|
| HPD | 2,367 | 45% |
| DPR | 669 | 13% |
| DOB | 536 | 10% |
| DOHMH | 529 | 10% |
| DOT | 414 | 8% |

## DQ-10 closed_date earlier than created_date (16 rows)

| Agency | Rows | Share |
|---|---:|---:|
| DEP | 11 | 69% |
| NYPD | 3 | 19% |
| DOT | 2 | 12% |

## DQ-07 missing latitude/longitude (768 rows)

| Agency | Rows | Share |
|---|---:|---:|
| DOT | 399 | 52% |
| NYPD | 138 | 18% |
| DSNY | 122 | 16% |
| DEP | 38 | 5% |
| DHS | 33 | 4% |

## DQ-04 borough not one of the five boroughs (51 rows)

| Agency | Rows | Share |
|---|---:|---:|
| DOT | 18 | 35% |
| TLC | 13 | 25% |
| DSNY | 7 | 14% |
| DCWP | 5 | 10% |
| DPR | 4 | 8% |

## DQ-13 community_board borough differs from borough (46 rows)

| Agency | Rows | Share |
|---|---:|---:|
| HPD | 27 | 59% |
| NYPD | 15 | 33% |
| DOHMH | 2 | 4% |
| DSNY | 2 | 4% |

## DQ-10 detail

- Gap between closed_date and created_date: 14 rows under 30 minutes, 2 rows over 30 days.

## DQ-13 detail

- community_board `08 BRONX` with borough `MANHATTAN`: 46 rows
