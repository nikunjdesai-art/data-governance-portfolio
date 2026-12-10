"""Run the data contracts against the tables built by ../lineage-regulatory-reporting,
log breaches with an escalation path, and measure CDE check coverage along the lineage.
Prerequisite: run ../lineage-regulatory-reporting/run_all.sh first."""
import csv, datetime as dt, json, os, pathlib
os.environ.setdefault("TQDM_DISABLE", "1")
import duckdb, pandas as pd, yaml
import great_expectations as gx

ROOT = pathlib.Path(__file__).resolve().parents[1]
P1 = ROOT.parent / "lineage-regulatory-reporting"
RAW, DB = P1 / "data/raw", P1 / "data/regulatory.duckdb"
REP = ROOT / "reports"; REP.mkdir(exist_ok=True)

frames = {t: pd.read_csv(RAW / f"{t.upper()}.tsv", sep="\t", dtype=str, keep_default_na=False) for t in ("por", "rc", "rcri")}
for t in ("rcri",):  # blanks mean "not reported": treat as missing for where_present checks
    frames[t] = frames[t].replace("", None)
rpt = duckdb.connect(str(DB), read_only=True).sql("select * from rpt_bank_condition_capital").df()
rpt["report_date_text"] = rpt["report_date"].astype(str)
rc = frames["rc"]
aoci = pd.to_numeric(rc["RCFDB530"].where(rc["RCFDB530"] != "", rc["RCONB530"]), errors="coerce")  # MDRM B530, AOCI
aoci.index = rc["IDRSSD"].astype(int)
rpt["equity_ex_aoci_plus_10pct"] = (rpt["total_equity_capital"] - rpt["idrssd"].map(aoci).fillna(0)) * 1.1
rpt["rwa_if_required"] = rpt["risk_weighted_assets"].where(~rpt["cblr_opt_in"].fillna(False), -1)
frames["rpt_bank_condition_capital"] = rpt

ctx = gx.get_context(mode="ephemeral")
src = ctx.data_sources.add_pandas("contracts")
results, breaches = [], []
for path in sorted((ROOT / "contracts").glob("*.yaml")):
    c = yaml.safe_load(path.read_text())
    for tbl in c["schema"]:
        df = frames[tbl["table"]]
        batch = src.add_dataframe_asset(f"{c['id']}-{tbl['table']}").add_batch_definition_whole_dataframe("all").get_batch(
            batch_parameters={"dataframe": df})
        for q in tbl["quality"]:
            kw = dict(q["kwargs"])
            if isinstance(kw.get("value_set"), str) and kw["value_set"].startswith("@"):
                t2, col2 = kw["value_set"][1:].split(".")
                kw["value_set"] = sorted(set(frames[t2][col2]))
            r = batch.validate(getattr(gx.expectations, q["gx"])(**kw)).result
            bad = int(r.get("unexpected_count") or 0)
            n = int(r.get("element_count") or len(df)) - (int(r.get("missing_count") or 0) if q.get("where_present") else 0)
            ok = bad == 0 if "unexpected_count" in r else bool(r.get("observed_value", True) is not False)
            row = dict(contract=c["id"], lineage_node=c["lineage_node"], table=tbl["table"], check=q["name"], cde=q["cde"],
                       expectation=q["gx"], severity=q["severity"], rows_checked=n, failing_rows=bad, passed=ok)
            results.append(row)
            if not ok:
                sample = r.get("partial_unexpected_list") or []
                breaches.append(dict(breach_id=f"BR-{len(breaches) + 1:03d}", detected=str(dt.date.today()), contract=c["id"],
                                     lineage_node=c["lineage_node"], check=q["name"], cde=q["cde"], severity=q["severity"],
                                     failing_rows=bad, sample=json.dumps(sample[:3], default=str),
                                     first_contact=c["escalation"][0], escalate_to=" -> ".join(c["escalation"][1:]),
                                     status="Open"))
res = pd.DataFrame(results); res.to_csv(REP / "contract_results.csv", index=False)
pd.DataFrame(breaches, columns=["breach_id", "detected", "contract", "lineage_node", "check", "cde", "severity", "failing_rows", "sample",
                                "first_contact", "escalate_to", "status"]).to_csv(REP / "breach_log.csv", index=False)

# ---- CDE coverage: dbt tests (P1) + contract checks --------------------------
reg = pd.read_csv(P1 / "lineage/cde_register.csv")
tested_dbt = set(reg.loc[reg["tests"] != "none yet", "cde"])
tested_contract = set(res["cde"])
cdes = list(reg["cde"])
before, after = len(tested_dbt & set(cdes)), len((tested_dbt | tested_contract) & set(cdes))
m = dict(contracts=res["contract"].nunique(), checks=len(res), passed=int(res["passed"].sum()), breaches=len(breaches),
         cdes=len(cdes), cde_checked_before=before, cde_checked_after=after, untested=[c for c in cdes if c not in tested_dbt | tested_contract])
(REP / "metrics.json").write_text(json.dumps(m, indent=2))
md = [f"# Contract run {dt.date.today()}\n",
      f"{m['contracts']} contracts · {m['checks']} checks · **{m['passed']} passed, {m['breaches']} breached** · "
      f"CDEs with an automated check: {before} of {len(cdes)} before contracts, **{after} of {len(cdes)}** after\n",
      "| Contract | Check | CDE | Severity | Rows checked | Failing | Result |", "|---|---|---|---|---|---|---|"]
md += [f"| {r.contract} | {r.check} | {r.cde} | {r.severity} | {r.rows_checked:,} | {r.failing_rows:,} | {'pass' if r.passed else '**breach**'} |" for r in res.itertuples()]
if breaches:
    md += ["\n## Breaches and escalation\n", "| Breach | Check | Failing rows | First contact | Escalates to |", "|---|---|---|---|---|"]
    md += [f"| {b['breach_id']} | {b['check']} | {b['failing_rows']:,} | {b['first_contact']} | {b['escalate_to']} |" for b in breaches]
(REP / "contract_report.md").write_text("\n".join(md) + "\n")
print(json.dumps(m))
