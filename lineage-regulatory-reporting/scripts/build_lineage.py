"""Derive column-level lineage from the compiled dbt SQL, then write:
  lineage/column_lineage.csv        report column -> staging column -> source (MDRM) column
  (lineage/openlineage_dbt_events.ndjson is written by the official dbt-ol integration in run_all.sh)
  lineage/cde_register.csv          critical data elements with owner, source, glossary term, tests
  reports/lineage_coverage.md       coverage metrics
  reports/lineage_graph.png         rendered lineage diagram

Lineage is parsed from the SQL (sqlglot), not typed by hand, so a column that is not
traceable to a source shows up as a gap.
"""
import csv, datetime as dt, json, pathlib, re
import sqlglot
from sqlglot.lineage import lineage

ROOT = pathlib.Path(__file__).resolve().parents[1]
DBT = ROOT / "dbt_project"
RAW = ROOT / "data" / "raw"
OUT_L, OUT_R = ROOT / "lineage", ROOT / "reports"
NS_SRC, NS_DB = "https://cdr.ffiec.gov/public", "duckdb://regulatory"

manifest = json.loads((DBT / "target/manifest.json").read_text())
catalog = json.loads((DBT / "target/catalog.json").read_text())
results = json.loads((DBT / "target/run_results.json").read_text())

# ---- schemas -------------------------------------------------------------
captions = {}
for f in RAW.glob("*_captions.tsv"):
    for code, cap in csv.reader(open(f), delimiter="\t"):
        captions[code] = cap.strip()
src_cols = {t: open(RAW / f"{t.upper()}.tsv").readline().rstrip("\n").split("\t") for t in ("por", "rc", "ri", "rcri")}
schema = {"ffiec_cdr": {t: {c: "varchar" for c in cols} for t, cols in src_cols.items()}, "main": {}}
models = {n["name"]: n for n in manifest["nodes"].values() if n["resource_type"] == "model"}
for name in models:
    cols = catalog["nodes"][f"model.regulatory_lineage.{name}"]["columns"]
    schema["main"][name] = {c: v["type"] for c, v in cols.items()}


def canon(table, col):
    """sqlglot lower-cases identifiers; map back to the real column name."""
    pool = src_cols[table] if table in src_cols else schema["main"][table]
    return next(c for c in pool if c.lower() == col.strip('"').lower())


def clean_sql(sql):
    sql = re.sub(r"read_csv\('\.\./data/raw/(\w+)\.tsv'[^)]*\)", lambda m: "ffiec_cdr." + m.group(1).lower(), sql)
    return sql.replace('"regulatory"."main".', "main.")


# ---- one hop per model ---------------------------------------------------
hops = {}  # (model, column) -> [(upstream_table, upstream_column)]
for name, node in models.items():
    sql = clean_sql(node["compiled_code"])
    for col in schema["main"][name]:
        ups = []
        for x in lineage(col, sql, schema=schema, dialect="duckdb").walk():
            if isinstance(x.expression, sqlglot.exp.Table):
                tbl = x.expression.name
                ups.append((tbl, canon(tbl, x.name.split(".")[-1])))
        hops[(name, col)] = sorted(set(ups))


def to_source(table, col, path):
    if table in src_cols:
        return [(path, table, col)]
    out = []
    for t, c in hops[(table, col)]:
        out += to_source(t, c, path + [f"{t}.{c}"])
    return out


REPORT = "rpt_bank_condition_capital"
rep_meta = models[REPORT]["columns"]
rows, traced = [], {}
for col in schema["main"][REPORT]:
    srcs = to_source(REPORT, col, [])
    traced[col] = srcs
    if not srcs:
        rows.append(dict(report_column=col, staging_column="", source_table="", source_column="", source_caption="", traced="no"))
    for path, t, c in srcs:
        rows.append(dict(report_column=col, staging_column=next((p for p in path if p.startswith("stg_")), ""),
                         source_table=f"FFIEC Call Report {t.upper()}", source_column=c,
                         source_caption=captions.get(c, "Institution register field" if t == "por" else ""), traced="yes"))
OUT_L.mkdir(exist_ok=True); OUT_R.mkdir(exist_ok=True)
with open(OUT_L / "column_lineage.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# ---- tests per column ----------------------------------------------------
status = {r["unique_id"]: (r["status"], r.get("failures") or 0) for r in results["results"]}
tests_by_col = {}
for n in manifest["nodes"].values():
    if n["resource_type"] != "test":
        continue
    cols = [n.get("column_name")] if n.get("column_name") else []
    if not cols:  # singular tests: attribute to the report columns they read
        where = n["raw_code"].lower().split("where", 1)[-1]
        cols = [c for c in schema["main"][REPORT] if re.search(rf"\b{c}\b", where)]
    for c in cols:
        tests_by_col.setdefault(c, []).append((n["name"], *status.get(n["unique_id"], ("not run", 0))))

# ---- CDE register --------------------------------------------------------
cde_rows = []
for col in schema["main"][REPORT]:
    meta = rep_meta.get(col, {}).get("meta", {})
    if not meta.get("cde"):
        continue
    srcs = traced[col]
    cde_rows.append(dict(
        cde=col, glossary_term=meta.get("glossary_term", ""), definition=rep_meta[col]["description"],
        owner=models[REPORT]["meta"]["owner"], steward=models[REPORT]["meta"]["steward"],
        source_columns="; ".join(sorted({c for _, _, c in srcs})) or "none (run variable)",
        lineage_traced="yes" if srcs else "no",
        tests="; ".join(f"{t} ({s}{', ' + str(f) + ' rows' if f else ''})" for t, s, f in tests_by_col.get(col, [])) or "none yet"))
with open(OUT_L / "cde_register.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(cde_rows[0])); w.writeheader(); w.writerows(cde_rows)

# ---- cross-check against the official OpenLineage dbt integration (dbt-ol) ----
ol_file = OUT_L / "openlineage_dbt_events.ndjson"
ol_cols = set()
if ol_file.exists():
    for line in ol_file.read_text().splitlines():
        e = json.loads(line)
        if e["eventType"] == "COMPLETE" and (f"{REPORT}.build.run" in e["job"]["name"] or e["job"]["name"].endswith(REPORT)):
            ol_cols = set(e["outputs"][0]["facets"].get("columnLineage", {}).get("fields", {}))

# ---- coverage report -----------------------------------------------------
cols = schema["main"][REPORT]
n_tr = sum(1 for c in cols if traced[c])
cdes = [c for c in cols if rep_meta.get(c, {}).get("meta", {}).get("cde")]
cde_tr = sum(1 for c in cdes if traced[c])
cde_test = sum(1 for c in cdes if tests_by_col.get(c))
documented = sum(1 for c in cols if rep_meta.get(c, {}).get("description"))
n_src = len({(t, c) for c in cols for _, t, c in traced[c]})
untraced = [c for c in cols if not traced[c]]
test_lines = "\n".join(f"| {r['unique_id'].split('.')[2]} | {r['status']} | {r.get('failures') or 0} |" for r in results["results"] if r["unique_id"].startswith("test."))
import duckdb
con = duckdb.connect(str(ROOT / "data/regulatory.duckdb"), read_only=True)
n_banks, cblr = con.sql(f"select count(*), sum(cblr_opt_in::int) from {REPORT}").fetchall()[0]
metrics = dict(report_columns=len(cols), traced=n_tr, coverage_pct=round(100 * n_tr / len(cols), 1), cdes=len(cdes), cde_traced=cde_tr,
               cde_tested=cde_test, documented=documented, source_columns=n_src, banks=n_banks, cblr=int(cblr), untraced=untraced,
               models=len(models), period="2026-09-30", openlineage_dbt_columns=len(ol_cols))
(OUT_R / "metrics.json").write_text(json.dumps(metrics, indent=2))
(OUT_R / "lineage_coverage.md").write_text(f"""# Lineage coverage: bank condition and capital report

Run date {dt.date.today()} · Call Report period {metrics['period']} · {n_banks:,} reporting banks · {len(models)} dbt models

| Metric | Result |
|---|---|
| Report columns traced to a source column | **{n_tr} of {len(cols)} ({metrics['coverage_pct']}%)** |
| Critical data elements (CDEs) traced to source | {cde_tr} of {len(cdes)} |
| CDEs with at least one automated test | {cde_test} of {len(cdes)} |
| Report columns with a business description | {documented} of {len(cols)} |
| Distinct FFIEC source columns (MDRM items) feeding the report | {n_src} |
| Cross-check: report columns with column lineage in the OpenLineage dbt events | {len(ol_cols)} of {len(cols)} |

**Not traced to a source column:** {', '.join(f'`{c}`' for c in untraced) or 'none'}. `report_date` is set from a run variable, so the lineage
parser correctly finds no source for it. The fix is to read the period from the filing itself, or to record the run variable as a governed input.

## Test results (dbt build)

| Test | Status | Failing rows |
|---|---|---|
{test_lines}

`assert_leverage_ratio_in_range` flags banks whose Tier 1 leverage ratio is above 100%. They are small
trust-focused institutions, so the values may be valid; the rule raises them for steward review rather than correcting them.
{cblr:,} of {n_banks:,} banks use the community bank leverage ratio and do not report risk-based ratios; the CET1 test allows for that.
""")

# ---- diagram -------------------------------------------------------------
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
show = ["total_assets", "total_deposits", "net_income_ytd", "tier1_capital", "tier1_leverage_ratio", "cet1_ratio", "report_date"]
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=110); ax.axis("off")
X = {"src": 0.02, "stg": 0.40, "rpt": 0.74}
for x, lab in [(X["src"], "FFIEC source (MDRM item)"), (X["stg"], "dbt staging"), (X["rpt"], "Regulatory report")]:
    ax.text(x, 1.0, lab, fontsize=11, weight="bold", color="#1f3a5f", transform=ax.transAxes)
ys = {c: 0.9 - i * 0.125 for i, c in enumerate(show)}
src_pos, stg_pos = {}, {}
for c in show:
    for path, t, sc in traced[c]:
        stg = next((p for p in path if p.startswith("stg_")), "")
        stg_pos.setdefault(stg, None); src_pos.setdefault((t, sc), None)
def place(keys, top=0.92, step=None):
    step = step or min(0.085, 0.86 / max(len(keys), 1))
    return {k: top - i * step for i, k in enumerate(keys)}
src_pos = place(list(src_pos), step=0.068); stg_pos = place(list(stg_pos), step=0.105)
box = dict(boxstyle="round,pad=0.3", fc="#ffffff", ec="#9aa9bb")
for (t, sc), y in src_pos.items():
    ax.text(X["src"], y, f"{t.upper()} · {sc}", fontsize=8.5, bbox=box, transform=ax.transAxes, va="center")
for s, y in stg_pos.items():
    ax.text(X["stg"], y, s, fontsize=8.5, bbox=dict(box, fc="#eef3f8"), transform=ax.transAxes, va="center")
for c, y in ys.items():
    ax.text(X["rpt"], y, c + ("  (CDE)" if rep_meta[c]["meta"].get("cde") else ""), fontsize=9,
            bbox=dict(box, fc="#fdf1e4" if traced[c] else "#fbe3e3", ec="#e8a33d" if traced[c] else "#c0392b"), transform=ax.transAxes, va="center")
    for path, t, sc in traced[c]:
        stg = next((p for p in path if p.startswith("stg_")), "")
        ax.annotate("", xy=(X["stg"] - 0.005, stg_pos[stg]), xytext=(X["src"] + 0.135, src_pos[(t, sc)]), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", color="#9aa9bb", lw=0.8))
        ax.annotate("", xy=(X["rpt"] - 0.005, y), xytext=(X["stg"] + 0.262, stg_pos[stg]), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", color="#e8a33d", lw=0.8))
    if not traced[c]:
        ax.text(X["rpt"] + 0.0, y - 0.05, "no source: lineage gap", fontsize=8, color="#c0392b", transform=ax.transAxes)
ax.text(0.02, -0.04, f"Column-level lineage parsed from compiled SQL. {n_tr} of {len(cols)} report columns traced ({metrics['coverage_pct']}%). Selected columns shown.",
        fontsize=9, color="#555", transform=ax.transAxes)
plt.savefig(OUT_R / "lineage_graph.png", bbox_inches="tight"); print(json.dumps(metrics))
