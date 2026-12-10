"""Build the trading-venue golden record from ISO 10383 MIC + GLEIF data, log breaks,
and validate the output with Great Expectations (GX Core)."""
import difflib, json, os, pathlib, re, unicodedata
os.environ.setdefault("TQDM_DISABLE", "1")
import pandas as pd
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT, REP = ROOT / "data", ROOT / "output", ROOT / "reports"
OUT.mkdir(exist_ok=True); REP.mkdir(exist_ok=True)
RULES = yaml.safe_load((ROOT / "rules/survivorship.yaml").read_text())["breaks"]

iso = pd.read_csv(DATA / "iso10383_mic.csv", dtype=str, keep_default_na=False)
iso.columns = ["mic", "operating_mic", "segment_type", "market_name", "iso_legal_name", "iso_lei", "market_category", "acronym",
               "venue_country", "city", "website", "status", "created", "last_update", "last_validation", "expiry", "comments"]
for c in iso.columns:
    iso[c] = iso[c].str.strip()
mp = pd.read_csv(DATA / "gleif_mic_lei.csv", dtype=str, keep_default_na=False).rename(columns={"LEI": "map_lei", "MIC": "mic"})
mp = mp.apply(lambda s: s.str.strip())
gl = pd.read_csv(DATA / "gleif_lei_records.csv", dtype=str, keep_default_na=False).set_index("lei")


def lei_checksum_ok(lei):
    """ISO 17442: 20 characters, last two are ISO 7064 MOD 97-10 check digits."""
    if not re.fullmatch(r"[A-Z0-9]{18}[0-9]{2}", lei or ""):
        return False
    return int("".join(str(int(ch, 36)) for ch in lei)) % 97 == 1


def norm(name):
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().upper()
    name = re.sub(r"[^A-Z0-9 ]", " ", name)
    drop = r"\b(LIMITED|LTD|INC|PLC|AG|SA|S A|SPA|S P A|GMBH|LLC|NV|BV|AB|ASA|AS|CORP|CORPORATION|COMPANY|CO|THE|DE|DU|LA)\b"
    return re.sub(r"\s+", " ", re.sub(drop, " ", name)).strip()


active = iso[iso["status"].isin(["ACTIVE", "UPDATED"])].copy()
dupe_maps = mp.groupby("mic")["map_lei"].nunique()
mp1 = mp.drop_duplicates("mic", keep="first").set_index("mic")
breaks, gold = [], []


def brk(mic, kind, detail):
    r = RULES[kind]
    breaks.append(dict(break_id=f"B{len(breaks) + 1:04d}", mic=mic, break_type=kind, severity=r["severity"],
                       detail=detail, owner=r["owner"], proposed_action=r["action"], status="Open"))


for _, v in active.iterrows():
    mic, iso_lei = v["mic"], v["iso_lei"]
    map_lei = mp1["map_lei"].get(mic, "")
    issued = lambda l: l in gl.index and gl.at[l, "registration_status"] == "ISSUED"
    for l, src in [(iso_lei, "ISO"), (map_lei, "GLEIF mapping")]:
        if l and not lei_checksum_ok(l):
            brk(mic, "LEI_CHECKSUM_INVALID", f"{src} LEI {l} fails the ISO 17442 check digits")
    if iso_lei and map_lei and iso_lei == map_lei:
        lei, lei_src = iso_lei, "both agree"
    elif iso_lei and map_lei:
        lei = iso_lei if issued(iso_lei) and not issued(map_lei) else map_lei
        lei_src = "conflict resolved by rule"
        brk(mic, "LEI_CONFLICT", f"ISO {iso_lei} vs GLEIF mapping {map_lei}; kept {lei}")
    elif iso_lei:
        lei, lei_src = iso_lei, "ISO only"
        brk(mic, "LEI_MISSING_IN_MAPPING", f"ISO carries {iso_lei}; GLEIF mapping has no row")
    elif map_lei:
        lei, lei_src = map_lei, "GLEIF mapping only"
        brk(mic, "LEI_MISSING_IN_ISO", f"GLEIF mapping carries {map_lei}; ISO LEI field is blank")
    else:
        lei, lei_src = "", "none"
    g = gl.loc[lei] if lei in gl.index else None
    if g is not None:
        if g["registration_status"] in ("LAPSED",):
            brk(mic, "LEI_LAPSED", f"{lei} registration {g['registration_status']}, renewal was due {g['next_renewal']}")
        if g["entity_status"] != "ACTIVE" or g["registration_status"] in ("RETIRED", "ANNULLED", "MERGED", "DUPLICATE"):
            brk(mic, "LEI_INACTIVE_ENTITY", f"{lei} entity {g['entity_status']}, registration {g['registration_status']}")
        if g["legal_country"] != v["venue_country"]:
            brk(mic, "COUNTRY_MISMATCH", f"venue country {v['venue_country']} vs operator legal country {g['legal_country']}")
        names = [g["legal_name"]] + [n for n in g["other_names"].split(" | ") if n]  # incl. GLEIF transliterated names
        sim = max(difflib.SequenceMatcher(None, norm(v["iso_legal_name"]), norm(n)).ratio() for n in names) if v["iso_legal_name"] else 1.0
        if sim < 0.8:
            brk(mic, "NAME_MISMATCH", f"ISO '{v['iso_legal_name']}' vs GLEIF '{g['legal_name']}' (similarity {sim:.2f})")
    gold.append(dict(mic=mic, operating_mic=v["operating_mic"], segment_type=v["segment_type"], market_name=v["market_name"],
                     market_category=v["market_category"], venue_country=v["venue_country"], city=v["city"], website=v["website"],
                     lei=lei, lei_source=lei_src,
                     legal_entity_name=g["legal_name"] if g is not None else v["iso_legal_name"],
                     legal_name_source="GLEIF" if g is not None else ("ISO" if v["iso_legal_name"] else "none"),
                     legal_country=g["legal_country"] if g is not None else "",
                     lei_registration_status=g["registration_status"] if g is not None else "",
                     entity_status=g["entity_status"] if g is not None else ""))

act_set, all_set = set(active["mic"]), set(iso["mic"])
for _, m in mp.iterrows():
    if m["mic"] not in all_set:
        brk(m["mic"], "MAPPING_TO_UNKNOWN_MIC", f"GLEIF maps {m['map_lei']} to a MIC not in ISO 10383")
    elif m["mic"] not in act_set:
        brk(m["mic"], "MAPPING_TO_INACTIVE_MIC", f"GLEIF maps {m['map_lei']} to an expired MIC")

gold = pd.DataFrame(gold); breaks = pd.DataFrame(breaks)
gold.to_csv(OUT / "venue_golden_record.csv", index=False)
breaks.to_csv(OUT / "breaks_log.csv", index=False)

# ---- reconciliation summary ---------------------------------------------
recon = gold["lei_source"].value_counts().reindex(["both agree", "conflict resolved by rule", "ISO only", "GLEIF mapping only", "none"]).fillna(0).astype(int)

# ---- data quality checks with GX Core -------------------------------------
import great_expectations as gx
ctx = gx.get_context(mode="ephemeral")
batch = ctx.data_sources.add_pandas("golden").add_dataframe_asset("venues").add_batch_definition_whole_dataframe("all").get_batch(
    batch_parameters={"dataframe": gold.assign(lei_or_null=gold["lei"].replace("", None))})
E = gx.expectations
checks = [
    ("MIC is unique", "Uniqueness", E.ExpectColumnValuesToBeUnique(column="mic")),
    ("MIC is 4 alphanumeric characters", "Validity", E.ExpectColumnValuesToMatchRegex(column="mic", regex=r"^[A-Z0-9]{4}$")),
    ("Operating MIC exists in the record set", "Consistency", E.ExpectColumnValuesToBeInSet(column="operating_mic", value_set=sorted(set(gold["mic"])))),
    ("Venue country is a 2-letter code", "Validity", E.ExpectColumnValuesToMatchRegex(column="venue_country", regex=r"^[A-Z]{2}$")),
    ("LEI format (where present)", "Validity", E.ExpectColumnValuesToMatchRegex(column="lei_or_null", regex=r"^[A-Z0-9]{18}[0-9]{2}$")),
    ("LEI populated", "Completeness", E.ExpectColumnValuesToNotBeNull(column="lei_or_null")),
    ("Legal entity name populated", "Completeness", E.ExpectColumnValuesToNotBeNull(column="legal_entity_name")),
    ("Surviving LEI is ISSUED (where present)", "Currency", E.ExpectColumnValuesToBeInSet(column="lei_registration_status", value_set=["ISSUED", ""])),
]
gold_rows = []
for name, dim, exp in checks:
    r = batch.validate(exp)
    res = r.result
    unexpected = res.get("unexpected_count", 0) or 0
    n = res.get("element_count", len(gold)) or len(gold)
    with_lei = int((gold["lei"] != "").sum())
    nonnull = with_lei if "(where present)" in name else n
    gold_rows.append(dict(check=name, dimension=dim, passed=bool(r.success), failing_rows=int(unexpected), rows_checked=int(nonnull),
                          pass_rate=round(100 * (1 - unexpected / nonnull), 2) if nonnull else 100.0))
checks_df = pd.DataFrame(gold_rows)
checks_df.to_csv(REP / "dq_checks.csv", index=False)
checksum_bad = int((gold["lei"].ne("") & ~gold["lei"].map(lei_checksum_ok)).sum())

meta = json.loads((DATA / "fetch_meta.json").read_text())
bt = breaks.groupby(["break_type", "severity"]).size().reset_index(name="count").sort_values("count", ascending=False)
metrics = dict(iso_rows=len(iso), active_mics=len(active), mapping_rows=len(mp), lei_records=meta["lei_record_returned"] if "lei_record_returned" in meta else meta["lei_records_returned"],
               golden_records=len(gold), with_lei=int((gold["lei"] != "").sum()), recon=recon.to_dict(), breaks=len(breaks),
               breaks_by_type=dict(zip(bt["break_type"], bt["count"].astype(int))), checks_passed=int(checks_df["passed"].sum()), checks=len(checks_df),
               checksum_invalid=checksum_bad, mics_with_multiple_mapped_leis=int((dupe_maps > 1).sum()))
(REP / "metrics.json").write_text(json.dumps(metrics, indent=2))
md = [f"# Trading-venue golden record: reconciliation report\n",
      f"Fetched {meta['fetched']} · ISO 10383 MIC list ({len(iso):,} rows, {len(active):,} active) · GLEIF MIC-to-LEI file {meta['mic_lei_file']} ({len(mp):,} pairs) · {meta['lei_records_returned']:,} GLEIF LEI records\n",
      "## LEI reconciliation (ISO 10383 vs GLEIF mapping), active MICs\n", "| Outcome | MICs |", "|---|---|"]
md += [f"| {k} | {v:,} |" for k, v in recon.items()]
md += [f"\nGolden records: **{len(gold):,}**, of which {metrics['with_lei']:,} carry a surviving LEI.\n", "## Breaks log summary\n", "| Break type | Severity | Count |", "|---|---|---|"]
md += [f"| {r.break_type} | {r.severity} | {r['count']:,} |" for _, r in bt.iterrows()]
md += [f"\nTotal open breaks: **{len(breaks):,}** (full log: `output/breaks_log.csv`, each with owner role and proposed action).\n",
       "## Data quality checks on the golden record (GX Core)\n", "| Check | Dimension | Result | Failing rows | Pass rate |", "|---|---|---|---|---|"]
md += [f"| {r.check} | {r.dimension} | {'pass' if r.passed else 'fail'} | {r.failing_rows:,} | {r.pass_rate}% |" for r in checks_df.itertuples()]
md += [f"\nLEIs failing the ISO 17442 check digits: {checksum_bad}. MICs mapped to more than one LEI in the GLEIF file: {metrics['mics_with_multiple_mapped_leis']}."]
(REP / "reconciliation_report.md").write_text("\n".join(md) + "\n")
print(json.dumps(metrics, indent=1))
