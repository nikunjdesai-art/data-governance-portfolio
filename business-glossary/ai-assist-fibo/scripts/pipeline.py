"""AI-assisted glossary drafting with steward review, grounded in FIBO.

Steps (all automated except the steward decision):
  1. ground   match each candidate term to a FIBO concept (exact label, alias, or fuzzy >= 0.85)
  2. draft    write a one-sentence definition with a LOCAL open model (Qwen2.5-1.5B-Instruct, greedy decoding)
  3. check    automatic pre-review checks: grounding, overlap with the FIBO definition, length,
              no new numbers, not circular -> triage for the steward
  4. package  review log (decisions blank until a human steward reviews) and OpenMetadata
              glossary-term payloads with status "Draft"
No paid API is called; nothing is published automatically.
"""
import csv, difflib, json, pathlib, re, sys, time
import yaml

HERE = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = HERE / "inputs", HERE / "output"
MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
STOP = set("a an the of or and to in on for by with is are be that which as from its it this at any".split())

fibo = list(csv.DictReader(open(DATA / "fibo_index.csv")))
by_label = {}
for r in fibo:
    by_label.setdefault(r["label"].lower(), r)
cands = yaml.safe_load((DATA / "term_candidates.yaml").read_text())


def ground(term, aliases):
    for q, kind in [(term.lower(), "exact label")] + [(a.lower(), "alias") for a in aliases]:
        if q in by_label:
            return by_label[q], kind, 1.0
    best = max(by_label, key=lambda l: difflib.SequenceMatcher(None, term.lower(), l).ratio())
    score = difflib.SequenceMatcher(None, term.lower(), best).ratio()
    return (by_label[best], "fuzzy", round(score, 2)) if score >= 0.85 else (None, "no match", round(score, 2))


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP]


def overlap(a, b):
    """Token F1 between draft and reference (content words)."""
    A, B = words(a), words(b)
    if not A or not B:
        return 0.0
    common = sum(min(A.count(w), B.count(w)) for w in set(A))
    if common == 0:
        return 0.0
    p, r = common / len(A), common / len(B)
    return round(2 * p * r / (p + r), 2)


def tidy(raw, term):
    """Deterministic clean-up: drop a leading 'The <term> (ABC) term refers to' so the definition starts with its genus."""
    pat = rf'^(the |a |an )?"?{re.escape(term)}"?( \([^)]*\))?( term| metric| category)?( in our dataset)?( refers to| is| are| measures| specifies| includes)?\s+'
    out = re.sub(pat, "", raw, flags=re.I)
    return out[:1].upper() + out[1:] if out != raw else raw


def main():
    OUT.mkdir(exist_ok=True)
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    rows, t0 = [], time.time()
    for c in cands:
        f, kind, score = ground(c["term"], c.get("aliases", []))
        ref = f["definition"] if f else ""
        prompt = (f"Draft a business glossary definition for a bank's data governance team.\n"
                  f"Term: {c['term']}\n"
                  + (f"Reference definition (FIBO ontology): {ref}\n" if ref else "Reference definition: none available.\n")
                  + f"How the term is used in our dataset: {c['usage']}\n"
                  "Write ONE plain-English sentence of at most 35 words. Do not start with the term itself. "
                  "Do not add facts, numbers or examples that are not in the reference or the usage note.")
        msgs = [{"role": "user", "content": prompt}]
        enc = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True)
        ids = enc["input_ids"]
        with torch.no_grad():
            gen = model.generate(**enc, max_new_tokens=70, do_sample=False)
        raw = " ".join(tok.decode(gen[0][ids.shape[1]:], skip_special_tokens=True).split())
        draft = tidy(raw, c["term"])
        # ---- automatic pre-review checks ----
        nums_in = set(re.findall(r"\d+(?:\.\d+)?", ref + " " + c["usage"] + " " + c["term"]))
        new_nums = sorted(set(re.findall(r"\d+(?:\.\d+)?", draft)) - nums_in)
        n_words = len(draft.split())
        ov = overlap(draft, ref) if ref else None
        circular = c["term"].lower() in " ".join(draft.lower().split()[:8])  # restates the term up front
        issues = []
        if not f: issues.append("no FIBO grounding")
        if ov is not None and ov < 0.2: issues.append("low overlap with FIBO definition")
        if n_words > 40: issues.append("too long")
        if new_nums: issues.append("adds numbers: " + ",".join(new_nums))
        if circular: issues.append("circular wording")
        rows.append(dict(term=c["term"], source_project=c["project"], source_field=c["field"],
                         fibo_label=f["label"] if f else "", fibo_iri=f["iri"] if f else "", fibo_match=kind, fibo_match_score=score,
                         fibo_definition=ref, ai_raw_output=raw, ai_draft=draft, draft_words=n_words, overlap_with_fibo=ov if ov is not None else "",
                         auto_checks="pass" if not issues else "; ".join(issues),
                         triage="Ready for steward review" if not issues else "Needs rework before review",
                         status="AI-drafted, pending steward review", model=MODEL))
        print(f"{c['term']}: {kind} | {draft[:90]}", flush=True)
    secs = round(time.time() - t0)
    keys = list(rows[0])
    with open(OUT / "glossary_drafts.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
    with open(OUT / "steward_review_log.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["term", "ai_draft", "triage", "decision (approve / edit / reject)", "final_definition", "steward", "review_date", "reason"])
        for r in rows:
            w.writerow([r["term"], r["ai_draft"], r["triage"], "", "", "", "", ""])
    payloads = [{"glossary": "Finance Reference Glossary", "name": r["term"].replace(" ", ""), "displayName": r["term"],
                 "description": r["ai_draft"], "status": "Draft",
                 "references": [{"name": "FIBO", "endpoint": r["fibo_iri"]}] if r["fibo_iri"] else [],
                 "tags": [{"tagFQN": "Governance.AIDrafted", "source": "Classification"}]} for r in rows]
    (OUT / "openmetadata_glossary_terms.json").write_text(json.dumps(payloads, indent=2, ensure_ascii=False))
    grounded = sum(1 for r in rows if r["fibo_iri"])
    ready = sum(1 for r in rows if r["triage"].startswith("Ready"))
    ovs = [r["overlap_with_fibo"] for r in rows if r["overlap_with_fibo"] != ""]
    metrics = dict(terms=len(rows), grounded=grounded, ready=ready, rework=len(rows) - ready,
                   median_overlap=sorted(ovs)[len(ovs) // 2] if ovs else None, seconds=secs, model=MODEL,
                   fibo_concepts=len(fibo), fibo_version=(DATA / "fibo_version.txt").read_text().strip(), approved=0)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
