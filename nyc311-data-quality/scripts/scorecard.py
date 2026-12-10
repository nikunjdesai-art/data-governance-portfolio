"""Extension: CDE register, DQ scorecard by dimension and by CDE, and an issue log with aging.
Reads the rule results (reports/results.csv) and the agency drill-down (reports/drilldown.md),
so it always reflects the latest run of run_checks.py and drilldown.py."""
import csv, datetime as dt, pathlib, re
import pandas as pd
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
res = pd.read_csv(ROOT / "reports/results.csv")
rules = {r["id"]: r for r in yaml.safe_load((ROOT / "rules/nyc311_rules.yaml").read_text())["rules"]}
today = dt.date.today()

# ---- CDE register --------------------------------------------------------
CDES = [  # cde, glossary term id, why critical, owner role, steward role
    ("unique_key", "BG-002", "Identifies each request; every count and join depends on it", "311 Data Owner (role)", "311 Data Steward (role)"),
    ("created_date", "BG-003", "Starts the service clock; drives volume and time-to-close reporting", "311 Data Owner (role)", "311 Data Steward (role)"),
    ("closed_date", "BG-004", "Stops the service clock; drives time-to-close reporting", "Responding agency (role)", "Agency Data Steward (role)"),
    ("status", "BG-005", "Determines open vs closed counts and backlog", "Responding agency (role)", "Agency Data Steward (role)"),
    ("borough", "BG-013", "Geographic roll-up for borough reporting", "311 Data Owner (role)", "311 Data Steward (role)"),
    ("community_board", "BG-014", "Geographic roll-up for district reporting", "311 Data Owner (role)", "311 Data Steward (role)"),
    ("incident_zip", "BG-011", "Neighborhood reporting and mapping", "311 Data Owner (role)", "311 Data Steward (role)"),
    ("latitude/longitude", "BG-015", "Mapping and spatial analysis", "Responding agency (role)", "Agency Data Steward (role)"),
]
def cols(rule):
    c = (rule.get("columns") or [rule.get("column")]) + [rule.get(k) for k in ("earlier", "later", "status_column", "borough_column")]
    return [x for x in c if x]
reg = []
for cde, term, why, owner, steward in CDES:
    names = cde.split("/")
    ids = [rid for rid, r in rules.items() if any(n in cols(r) for n in names)]
    sub = res[res["id"].isin(ids)]
    reg.append(dict(cde=cde, glossary_term=term, why_critical=why, owner=owner, steward=steward, rules=" ".join(ids),
                    rows_checked=int(sub["rows_checked"].max()), failing_rows=int(sub["failures"].sum()),
                    min_pass_rate=round(100 * sub["pass_rate"].min(), 2), rules_failed=int((sub["result"] == "FAIL").sum()),
                    status="At risk" if (sub["result"] == "FAIL").any() else "Healthy"))
reg = pd.DataFrame(reg)
reg.to_csv(ROOT / "governance/cde_register.csv", index=False)

# ---- scorecard by dimension ----------------------------------------------
dim = res.groupby("dimension").agg(rules=("id", "count"), passed=("result", lambda s: int((s == "PASS").sum())),
                                   avg_pass_rate=("pass_rate", "mean"), worst_rule=("pass_rate", "idxmin")).reset_index()
dim["worst_rule"] = dim["worst_rule"].map(lambda i: f"{res.at[i, 'id']} ({100 * res.at[i, 'pass_rate']:.2f}%)")
dim["avg_pass_rate"] = (100 * dim["avg_pass_rate"]).round(2)
overall = round(100 * res["pass_rate"].mean(), 2)
dim.to_csv(ROOT / "reports/scorecard.csv", index=False)

# ---- issue log -------------------------------------------------------------
drill = {}
for block in re.split(r"\n## ", (ROOT / "reports/drilldown.md").read_text())[1:]:
    rid = block.split()[0]
    top = re.search(r"\| (\w+) \| ([\d,]+) \| (\d+)% \|", block)
    if top:
        drill[rid] = (top.group(1), top.group(3))
SLA = {"critical": 5, "high": 10, "medium": 30}
log_path = ROOT / "governance/issue_log.csv"
existing = {r["rule"]: r for r in csv.DictReader(open(log_path))} if log_path.exists() else {}
NEXT = {
    "DQ-12": "Agree with the owning agency which field is the truth; fix status or closure logic at source",
    "DQ-15": "Confirm with agencies whether statuses are current; report backlog as an operational KPI",
    "DQ-10": "Triage by gap size: minutes suggest timestamp precision; long gaps need record review",
    "DQ-13": "Confirm the board/borough boundary rule; log as known exception if valid and tune the rule",
    "DQ-07": "Set a location-completeness target with the agencies that contribute most",
}
issues = []
for _, r in res.iterrows():
    if r["failures"] == 0 or r["id"] not in NEXT:
        continue
    prev = existing.get(r["id"], {})
    opened = dt.date.fromisoformat(prev["opened"]) if prev.get("opened") else today
    agency, share = drill.get(r["id"], ("", ""))
    sev = r["severity"]
    issues.append(dict(issue_id=prev.get("issue_id") or f"ISS-{len(issues) + 1:03d}", rule=r["id"], description=r["rule"],
                       cde=", ".join(cols(rules[r["id"]])), failing_rows=int(r["failures"]),
                       breach="Below threshold" if r["result"] == "FAIL" else "Within threshold, investigate",
                       severity=sev, owner=f"{agency} (largest share, {share}%)" if agency else "311 Data Steward (role)",
                       opened=opened.isoformat(), target=(opened + dt.timedelta(days=SLA.get(sev, 30))).isoformat(),
                       age_days=(today - opened).days, status=prev.get("status") or "Open", next_action=NEXT[r["id"]]))
pd.DataFrame(issues).to_csv(log_path, index=False)

md = [f"# Data quality scorecard\n", f"Run {today} · {len(res)} rules · overall average pass rate **{overall}%** · "
      f"{int((res['result'] == 'PASS').sum())} of {len(res)} rules at or above threshold\n",
      "## By dimension\n", "| Dimension | Rules | Passed | Avg pass rate | Weakest rule |", "|---|---|---|---|---|"]
md += [f"| {d.dimension} | {d.rules} | {d.passed} | {d.avg_pass_rate}% | {d.worst_rule} |" for d in dim.itertuples()]
md += ["\n## By critical data element (CDE)\n", "| CDE | Rules | Failing rows | Lowest pass rate | Status |", "|---|---|---|---|---|"]
md += [f"| {c.cde} | {c.rules} | {c.failing_rows:,} | {c.min_pass_rate}% | {c.status} |" for c in reg.itertuples()]
md += ["\n## Open issues\n", "| Issue | Rule | Failing rows | Breach | Owner | Opened | Target | Age (days) |", "|---|---|---|---|---|---|---|---|"]
md += [f"| {i['issue_id']} | {i['rule']} | {i['failing_rows']:,} | {i['breach']} | {i['owner']} | {i['opened']} | {i['target']} | {i['age_days']} |" for i in issues]
md += ["\nAge is recalculated on every run from the date an issue was first opened; the log keeps that date across runs."]
(ROOT / "reports/scorecard.md").write_text("\n".join(md) + "\n")
print(overall, len(reg), (reg.status == "At risk").sum(), len(issues))
