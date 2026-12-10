"""Check the logical model against the physical data and measure how well entities connect.
Writes data-model/model_check.md and data-model/logical_model.png."""
import json, os, pathlib
import duckdb, pandas as pd, yaml

HERE = pathlib.Path(__file__).resolve().parents[1]; REPO = HERE.parent
m = yaml.safe_load((HERE / "data-model/logical_model.yaml").read_text())


def load(physical):
    if "::" in physical:
        db, tbl = physical.split("::")
        cwd = os.getcwd(); os.chdir(REPO / "lineage-regulatory-reporting/dbt_project")  # staging views use relative paths
        try:
            return duckdb.connect(str(REPO / db), read_only=True).sql(f"select * from {tbl}").df()
        finally:
            os.chdir(cwd)
    return pd.read_csv(REPO / physical, dtype=str, keep_default_na=False)


frames, rows = {}, []
for name, e in m["entities"].items():
    df = frames[name] = load(e["physical"])
    for logical, col in e["attributes"].items():
        rows.append(dict(entity=name, attribute=logical, physical_column=col, exists=col in df.columns))
attr = pd.DataFrame(rows)

# relationship checks on real data
rel_rows = []
def keyset(ent, col):
    return set(frames[ent][col].dropna().astype(str).str.strip()) - {""}
gl_terms = keyset("Glossary Term", "term")
cde = frames["Critical Data Element"]
checks = [
    ("Every Financial Position row has a Reporting Institution", keyset("Financial Position", "idrssd") <= keyset("Reporting Institution", "idrssd"), ""),
    ("Venue LEIs found in GLEIF Legal Entity records", None,
     f"{len(keyset('Trading Venue', 'lei') & keyset('Legal Entity', 'lei')):,} of {len(keyset('Trading Venue', 'lei')):,}"),
    ("Segment venues whose operating MIC exists", None,
     f"{int(frames['Trading Venue']['operating_mic'].isin(frames['Trading Venue']['mic']).sum()):,} of {len(frames['Trading Venue']):,}"),
    ("CDEs whose glossary term exists in the glossary", None,
     f"{int(cde['glossary_term'].isin(gl_terms).sum())} of {len(cde)}"),
    ("CDEs that are attributes of Financial or Capital Position", None,
     f"{int(cde['cde'].isin(list(m['entities']['Financial Position']['attributes']) + list(m['entities']['Capital Position']['attributes'])).sum())} of {len(cde)}"),
]
for name, ok, detail in checks:
    rel_rows.append(dict(check=name, result=("pass" if ok else "fail") if ok is not None else detail))
cde_unmapped = sorted(set(cde["glossary_term"]) - gl_terms)
md = ["# Logical model check\n", f"{len(m['entities'])} entities · {len(attr)} logical attributes · "
      f"**{int(attr.exists.sum())} of {len(attr)}** map to an existing physical column · {len(m['relationships'])} relationships\n",
      "| Relationship check (on the real data) | Result |", "|---|---|"]
md += [f"| {r['check']} | {r['result']} |" for r in rel_rows]
md += [f"\nCDE glossary terms not yet in the glossary: {', '.join(cde_unmapped) or 'none'}.",
       "Known gap: the Call Report panel carries no LEI, so Reporting Institution -> Legal Entity cannot be joined from these sources."]
(HERE / "data-model/model_check.md").write_text("\n".join(md) + "\n")
(HERE / "data-model/model_check.json").write_text(json.dumps(dict(entities=len(m["entities"]), attributes=len(attr), mapped=int(attr.exists.sum()),
    relationships=len(m["relationships"]), checks=rel_rows, cde_terms_missing=cde_unmapped), indent=2))

# ---- diagram ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
pos = {"Reporting Institution": (0.12, 0.78), "Financial Position": (0.12, 0.40), "Capital Position": (0.40, 0.40),
       "Critical Data Element": (0.40, 0.08), "Glossary Term": (0.70, 0.08), "Legal Entity": (0.70, 0.78), "Trading Venue": (0.70, 0.40)}
fig, ax = plt.subplots(figsize=(11, 6.4), dpi=110); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(-0.08, 1)
W, H = 0.2, 0.13
patches = {}
for name, (x, y) in pos.items():
    e = m["entities"][name]
    patches[name] = ax.add_patch(plt.Rectangle((x, y), W, H, fc="#fdf1e4" if name in ("Critical Data Element", "Glossary Term") else "#eef3f8", ec="#1f3a5f", lw=1, zorder=3))
    ax.text(x + W / 2, y + 0.095, name, ha="center", fontsize=9.5, weight="bold", color="#1f3a5f", zorder=4)
    ax.text(x + W / 2, y + 0.055, f"key: {e['key'] if isinstance(e['key'], str) else ' + '.join(e['key'])}", ha="center", fontsize=7.5, color="#333", zorder=4)
    ax.text(x + W / 2, y + 0.02, e["system_of_origin"][:36], ha="center", fontsize=7, color="#777", style="italic", zorder=4)
for r in m["relationships"]:
    if r["from"] == r["to"]:
        continue
    (x1, y1), (x2, y2) = pos[r["from"]], pos[r["to"]]
    gap = "gap" in r["label"]
    c1, c2 = (x1 + W / 2, y1 + H / 2), (x2 + W / 2, y2 + H / 2)
    ax.annotate("", xy=c2, xytext=c1, arrowprops=dict(arrowstyle="-|>", color="#c0392b" if gap else "#7d8ea3", lw=1.1, ls="--" if gap else "-",
                patchA=patches[r["from"]], patchB=patches[r["to"]], shrinkA=2, shrinkB=2), zorder=2)
    ax.text((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2 + 0.015, r["label"], fontsize=7.5, color="#c0392b" if gap else "#555", ha="center",
            bbox=dict(fc="white", ec="none", pad=1), zorder=5)
ax.text(0.0, -0.06, f"{int(attr.exists.sum())} of {len(attr)} logical attributes verified against physical columns. Dashed red = known gap.", fontsize=8.5, color="#555")
plt.savefig(HERE / "data-model/logical_model.png", bbox_inches="tight")
print(open(HERE / "data-model/model_check.md").read())
