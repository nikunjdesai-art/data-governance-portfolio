"""Policy-as-code: check the repo's registers and run outputs against policy statements POL-01..POL-08
(governance-policy-operating-model/data-governance-policy.md). Exit code 1 if a blocking control fails."""
import csv, json, pathlib, sys
import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[2]
OUT = REPO / "governance-automation/reports"; OUT.mkdir(exist_ok=True)
rd = lambda p: pd.read_csv(REPO / p, dtype=str, keep_default_na=False)

p1 = rd("lineage-regulatory-reporting/lineage/cde_register.csv").assign(domain="Regulatory reporting (FFIEC)")
nyc = rd("nyc311-data-quality/governance/cde_register.csv").assign(domain="NYC 311")
gl_ai = rd("business-glossary/ai-assist-fibo/output/glossary_drafts.csv")
gl_nyc = rd("business-glossary/glossary.csv")
review = rd("business-glossary/ai-assist-fibo/output/steward_review_log.csv")
contracts = rd("contract-keeper/reports/contract_results.csv")
breaches = rd("contract-keeper/reports/breach_log.csv")
issues = rd("nyc311-data-quality/governance/issue_log.csv")
dq = rd("nyc311-data-quality/reports/results.csv")
p2 = rd("reference-data-golden-record/reports/dq_checks.csv")
om = json.loads((REPO / "business-glossary/ai-assist-fibo/output/openmetadata_glossary_terms.json").read_text())

ai_terms = set(gl_ai["term"]); nyc_terms = set(gl_nyc["term_id"])
approved = set(review.loc[review.iloc[:, 3].str.lower().isin(["approve", "edit"]), "term"])
res = []
def add(pid, control, passed, total, blocking=False, note=""):
    res.append(dict(policy=pid, control=control, compliant=passed, in_scope=total,
                    rate=round(100 * passed / total, 1) if total else 100.0, blocking=blocking, note=note))

cdes = pd.concat([p1[["cde", "owner", "steward", "glossary_term", "domain"]], nyc[["cde", "owner", "steward", "glossary_term", "domain"]]])
add("POL-01", "CDE has an owner role and a steward role", int(((cdes.owner != "") & (cdes.steward != "")).sum()), len(cdes), blocking=True)
linked = p1.glossary_term.isin(ai_terms).sum() + nyc.glossary_term.isin(nyc_terms).sum()
add("POL-02", "CDE is linked to a glossary term that exists", int(linked), len(cdes))
add("POL-02", "CDE's glossary definition is steward-approved", int(p1.glossary_term.isin(approved).sum()), len(p1),
    note="FFIEC CDEs only; FIBO-based drafts await steward review")
p1_checked = set(contracts.cde) | set(p1.loc[p1.tests != "none yet", "cde"])
nyc_ruled = nyc.rules.str.len() > 0
add("POL-03", "CDE has at least one automated DQ rule or contract check", int(p1.cde.isin(p1_checked).sum() + nyc_ruled.sum()), len(cdes))
add("POL-04", "Regulatory-report CDE traced to its system of origin", int((p1.lineage_traced == "yes").sum()), len(p1))
failing_rules = set(dq.loc[dq.result == "FAIL", "id"])
add("POL-05", "Failing DQ rule has an issue with owner, target date and age", len(failing_rules & set(issues.rule)), len(failing_rules), blocking=True)
add("POL-05", "Contract breach logged with first contact and escalation path", int(((breaches.first_contact != "") & (breaches.escalate_to != "")).sum()), len(breaches), blocking=True)
uniq = p2.loc[p2.check == "MIC is unique", "passed"].eq("True").all()
add("POL-06", "Golden record has one row per key (MIC)", int(uniq), 1, blocking=True)
published_unapproved = [t for t in om if t["status"] != "Draft" and t["displayName"] not in approved]
add("POL-07", "No AI-drafted term published without steward approval", len(om) - len(published_unapproved), len(om), blocking=True)
add("POL-08", "Regulatory-report CDE covered by a data contract check", int(p1.cde.isin(set(contracts.cde)).sum()), len(p1))

df = pd.DataFrame(res); df.to_csv(OUT / "policy_compliance.csv", index=False)
blocking_fail = df[(df.blocking) & (df.compliant < df.in_scope)]
overall = round(100 * df.compliant.sum() / df.in_scope.sum(), 1)
md = ["# Policy compliance (policy-as-code)\n", f"{len(df)} controls across {df.policy.nunique()} policy statements · "
      f"{int((df.compliant == df.in_scope).sum())} fully compliant · overall {overall}% of in-scope items · "
      f"blocking failures: {len(blocking_fail)}\n", "| Policy | Control | Compliant | Rate | Blocking | Note |", "|---|---|---|---|---|---|"]
md += [f"| {r.policy} | {r.control} | {r.compliant} of {r.in_scope} | {r.rate}% | {'yes' if r.blocking else 'no'} | {r.note} |" for r in df.itertuples()]
(OUT / "policy_compliance.md").write_text("\n".join(md) + "\n")
(OUT / "metrics.json").write_text(json.dumps(dict(controls=len(df), fully_compliant=int((df.compliant == df.in_scope).sum()), overall=overall,
                                                    blocking_failures=len(blocking_fail)), indent=2))
print("\n".join(md))
sys.exit(1 if len(blocking_fail) else 0)
