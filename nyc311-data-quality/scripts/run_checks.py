"""Run the NYC 311 data quality rules and write a results report.

Usage:  python scripts/run_checks.py [--data data/nyc311_sample.csv]
Outputs: reports/results.csv, reports/results.md, reports/pass_rates.png
"""
import argparse
import datetime as dt
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAVY, RUST, MUTED = "#0f2a4a", "#c85c3c", "#555555"


def ts(s):
    return pd.to_datetime(s, errors="coerce")


def scopes(df):
    return {
        None: pd.Series(True, index=df.index),
        "incident_zip_present": df["incident_zip"].notna(),
        "coordinates_present": df["latitude"].notna() & df["longitude"].notna(),
        "closed_date_present": df["closed_date"].notna(),
        "not_closed": df["status"].ne("Closed"),
    }


def evaluate(rule, df, now):
    """Return a boolean Series: True = row passes the rule."""
    c = rule["check"]
    if c == "not_null":
        return df[rule["column"]].notna()
    if c == "not_null_all":
        return df[rule["columns"]].notna().all(axis=1)
    if c == "unique":
        return ~df[rule["column"]].duplicated(keep=False)
    if c == "valid_timestamp":
        return ts(df[rule["column"]]).notna()
    if c == "in_set":
        return df[rule["column"]].isin(rule["allowed"])
    if c == "regex":
        return df[rule["column"]].astype(str).str.fullmatch(rule["pattern"])
    if c == "bbox":
        b = rule["bounds"]
        lat = pd.to_numeric(df[rule["lat"]], errors="coerce")
        lon = pd.to_numeric(df[rule["lon"]], errors="coerce")
        return lat.between(b["lat_min"], b["lat_max"]) & lon.between(b["lon_min"], b["lon_max"])
    if c == "column_order":
        return ts(df[rule["later"]]) >= ts(df[rule["earlier"]])
    if c == "conditional_not_null":
        w = rule["when"]
        return ~(df[w["column"]].eq(w["equals"]) & df[rule["column"]].isna())
    if c == "conditional_equals":
        return ~(df[rule["when_not_null"]].notna() & df[rule["column"]].ne(rule["equals"]))
    if c == "board_matches_borough":
        board_boro = df[rule["column"]].str.split(" ", n=1).str[1]
        return board_boro.eq(df[rule["borough_column"]])
    if c == "not_future":
        ok = pd.Series(True, index=df.index)
        for col in rule["columns"]:
            ok &= ~(ts(df[col]) > now)
        return ok
    if c == "closed_or_within_days":
        young = (now - ts(df[rule["column"]])).dt.days <= rule["days"]
        return df[rule["status_column"]].eq("Closed") | young
    raise ValueError(f"Unknown check: {c}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default=str(ROOT / "data/nyc311_sample.csv"))
    p.add_argument("--rules", default=str(ROOT / "rules/nyc311_rules.yaml"))
    a = p.parse_args()

    df = pd.read_csv(a.data, dtype=str)
    cfg = yaml.safe_load(open(a.rules))
    now = pd.Timestamp.now().floor("s")  # NYC Open Data timestamps are local (America/New_York)
    sc = scopes(df)

    rows = []
    for r in cfg["rules"]:
        scope = sc[r.get("applies_to")]
        passed = evaluate(r, df, now).fillna(False)[scope]
        n, fails = int(scope.sum()), int((~passed).sum())
        rate = 1 - fails / n if n else 1.0
        rows.append({
            "id": r["id"], "short": r.get("short", r["id"]), "rule": r["name"], "dimension": r["dimension"],
            "severity": r["severity"], "rows_checked": n, "failures": fails,
            "pass_rate": round(rate, 6), "threshold": r["threshold"],
            "result": "PASS" if rate >= r["threshold"] else "FAIL",
        })
    res = pd.DataFrame(rows)
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    res.to_csv(out / "results.csv", index=False)

    # Chart: failing rows per rule (log scale), rust = below threshold
    fig, ax = plt.subplots(figsize=(9, 6))
    lab = (res["id"] + "  " + res["short"])[::-1]
    fails = res["failures"][::-1]
    colors = [NAVY if x == "PASS" else RUST for x in res["result"]][::-1]
    ax.barh(lab, fails.clip(lower=0.8), color=colors)
    ax.set_xscale("log")
    ax.set_xlim(0.8, max(10, fails.max()) * 30)
    for i, (f, r, n) in enumerate(zip(fails, res["pass_rate"][::-1], res["rows_checked"][::-1])):
        txt = "0 failures" if f == 0 else f"{f:,} of {n:,}  ({(1-r)*100:.2f}%)"
        ax.text(max(f, 0.8) * 1.15, i, txt, va="center", fontsize=8, color=MUTED)
    ax.set_xlabel("Failing rows (log scale)   navy = within threshold, rust = below threshold")
    ax.set_title(f"NYC 311 data quality: {len(df):,} service requests, {len(res)} rules",
                 loc="left", color=NAVY, fontsize=12, fontweight="bold")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    fig.savefig(out / "pass_rates.png", dpi=150)

    # Markdown
    created = ts(df["created_date"])
    by_dim = res.groupby("dimension").agg(rules=("id", "count"),
                                          failed=("result", lambda s: (s == "FAIL").sum()))
    md = [
        "# NYC 311 data quality results", "",
        f"- Run time: {now:%Y-%m-%d %H:%M} (America/New_York)",
        f"- Rows checked: {len(df):,}",
        f"- created_date range in sample: {created.min():%Y-%m-%d %H:%M} to {created.max():%Y-%m-%d %H:%M}",
        f"- Rules: {len(res)}  |  Passed: {(res.result=='PASS').sum()}  |  Failed: {(res.result=='FAIL').sum()}",
        "", "![Pass rates](pass_rates.png)", "",
        "| ID | Rule | Dimension | Severity | Rows checked | Failures | Pass rate | Threshold | Result |",
        "|---|---|---|---|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        md.append(f"| {r['id']} | {r['rule']} | {r['dimension']} | {r['severity']} | {r['rows_checked']:,} | "
                  f"{r['failures']:,} | {r['pass_rate']*100:.3f}% | {r['threshold']*100:.1f}% | {r['result']} |")
    md += ["", "## By dimension", "", "| Dimension | Rules | Failed |", "|---|---:|---:|"]
    for d, r in by_dim.iterrows():
        md.append(f"| {d} | {r.rules} | {r.failed} |")
    (out / "results.md").write_text("\n".join(md) + "\n")
    print(res.to_string(index=False))


if __name__ == "__main__":
    main()
