"""Index FIBO (EDM Council Financial Industry Business Ontology) labels and definitions.

Usage: git clone --depth 1 https://github.com/edmcouncil/fibo.git /tmp/fibo
       python scripts/build_fibo_index.py /tmp/fibo
Writes data/fibo_index.csv (iri, label, definition, module). FIBO is MIT-licensed.
"""
import csv, pathlib, subprocess, sys
from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS

src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fibo")
out = pathlib.Path(__file__).resolve().parents[1] / "inputs" / "fibo_index.csv"
commit = subprocess.run(["git", "-C", str(src), "log", "-1", "--format=%h %cs"], capture_output=True, text=True).stdout.strip()
rows = {}
for f in sorted(src.rglob("*.rdf")):
    rel = f.relative_to(src).as_posix()
    if rel.startswith(("etc/", "EXMP/")) or "/Metadata" in rel or rel.split("/")[0] not in {"FND", "BE", "FBC", "SEC", "LOAN", "DER", "IND", "BP", "CAE", "MD"}:
        continue
    g = Graph()
    try:
        g.parse(f, format="xml")
    except Exception as e:  # keep going; report the file
        print("skip", rel, e); continue
    for s in set(g.subjects(RDF.type, OWL.Class)) | set(g.subjects(RDF.type, OWL.ObjectProperty)) | set(g.subjects(RDF.type, OWL.NamedIndividual)):
        if not isinstance(s, URIRef):
            continue
        label = next((str(o) for o in g.objects(s, RDFS.label) if getattr(o, "language", None) in (None, "en")), None)
        definition = next((str(o) for o in g.objects(s, SKOS.definition)), None)
        if label and definition and str(s) not in rows:
            rows[str(s)] = dict(iri=str(s), label=label, definition=" ".join(definition.split()), module="/".join(rel.split("/")[:2]))
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["iri", "label", "definition", "module"]); w.writeheader(); w.writerows(rows.values())
(out.parent / "fibo_version.txt").write_text(f"edmcouncil/fibo master @ {commit}\n")
print(len(rows), "FIBO concepts indexed from", commit)
