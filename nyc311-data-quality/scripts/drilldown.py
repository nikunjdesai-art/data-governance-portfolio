"""Break down the failing rows for the rules that need follow-up, by agency.

Usage: python scripts/drilldown.py   ->  reports/drilldown.md
"""
import pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/nyc311_sample.csv", dtype=str)
created, closed = pd.to_datetime(df.created_date), pd.to_datetime(df.closed_date)
now = pd.Timestamp.now().floor("s")

sets = {
    "DQ-12 closed_date present but status not Closed": df[closed.notna() & df.status.ne("Closed")],
    "DQ-15 not Closed more than 30 days after creation": df[df.status.ne("Closed") & ((now - created).dt.days > 30)],
    "DQ-10 closed_date earlier than created_date": df[closed < created],
    "DQ-07 missing latitude/longitude": df[df.latitude.isna() | df.longitude.isna()],
    "DQ-04 borough not one of the five boroughs": df[~df.borough.isin(["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"])],
    "DQ-13 community_board borough differs from borough": df[df.community_board.str.split(" ", n=1).str[1].ne(df.borough)],
}
md = ["# Drill-down of failing rows by agency", ""]
for name, s in sets.items():
    md += [f"## {name} ({len(s):,} rows)", "", "| Agency | Rows | Share |", "|---|---:|---:|"]
    for a, n in s.agency.value_counts().head(5).items():
        md.append(f"| {a} | {n:,} | {n/len(s)*100:.0f}% |")
    md.append("")
gap = (created - closed)[closed < created]
md += ["## DQ-10 detail", "",
       f"- Gap between closed_date and created_date: {int((gap < pd.Timedelta(minutes=30)).sum())} rows under 30 minutes, "
       f"{int((gap > pd.Timedelta(days=30)).sum())} rows over 30 days.", ""]
md += ["## DQ-13 detail", ""]
for (b, bo), n in sets["DQ-13 community_board borough differs from borough"][["community_board", "borough"]].value_counts().items():
    md.append(f"- community_board `{b}` with borough `{bo}`: {n} rows")
(ROOT / "reports/drilldown.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
