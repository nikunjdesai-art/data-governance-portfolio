"""Download the three public reference sources used for the venue golden record.

1. ISO 10383 Market Identifier Codes (MIC), published by the ISO 20022 registration authority
   https://www.iso20022.org/market-identifier-codes
2. GLEIF MIC-to-LEI relationship file (latest)
   https://www.gleif.org/en/lei-data/lei-mapping/download-mic-to-lei-relationship-files
3. GLEIF LEI records (Level 1) for every LEI referenced by sources 1 and 2, via the public GLEIF API
   https://api.gleif.org/api/v1/lei-records
"""
import io, json, pathlib, time, zipfile
import pandas as pd
import requests

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
UA = {"User-Agent": "Mozilla/5.0 (data-governance-portfolio; public data)"}


def main():
    DATA.mkdir(exist_ok=True)
    mic = requests.get("https://www.iso20022.org/sites/default/files/ISO10383_MIC/ISO10383_MIC.csv", headers=UA, timeout=60)
    (DATA / "iso10383_mic.csv").write_bytes(mic.content)

    meta = requests.get("https://mapping.gleif.org/api/v2/mic-lei/latest", timeout=60).json()["data"]
    z = zipfile.ZipFile(io.BytesIO(requests.get(meta["attributes"]["downloadLink"], timeout=120).content))
    name = next(n for n in z.namelist() if n.endswith(".csv"))
    (DATA / "gleif_mic_lei.csv").write_bytes(z.read(name))

    iso = pd.read_csv(DATA / "iso10383_mic.csv", dtype=str, keep_default_na=False)
    mp = pd.read_csv(DATA / "gleif_mic_lei.csv", dtype=str, keep_default_na=False)
    leis = sorted({x.strip() for x in list(iso["LEI"]) + list(mp["LEI"]) if x.strip()})
    records = []
    for i in range(0, len(leis), 100):
        batch = leis[i:i + 100]
        r = requests.get("https://api.gleif.org/api/v1/lei-records",
                         params={"filter[lei]": ",".join(batch), "page[size]": 200}, timeout=60)
        r.raise_for_status()
        for d in r.json()["data"]:
            a = d["attributes"]; e = a["entity"]; reg = a["registration"]
            translit = [n["name"] for n in (e.get("transliteratedOtherEntityNames") or []) + (e.get("otherNames") or [])]
            records.append(dict(lei=a["lei"], legal_name=e["legalName"]["name"], other_names=" | ".join(translit),
                                legal_country=e["legalAddress"]["country"], hq_country=e["headquartersAddress"]["country"],
                                entity_status=e["status"], registration_status=reg["status"],
                                next_renewal=(reg.get("nextRenewalDate") or "")[:10], last_update=(reg.get("lastUpdateDate") or "")[:10],
                                managing_lou=reg.get("managingLou", "")))
        time.sleep(0.3)
    pd.DataFrame(records).to_csv(DATA / "gleif_lei_records.csv", index=False)
    (DATA / "fetch_meta.json").write_text(json.dumps({
        "fetched": time.strftime("%Y-%m-%d"), "mic_lei_file": meta["attributes"]["fileName"],
        "iso_rows": len(iso), "mapping_rows": len(mp), "leis_requested": len(leis), "lei_records_returned": len(records)}, indent=2))
    print(f"ISO MIC rows {len(iso)}, MIC-LEI pairs {len(mp)}, LEIs requested {len(leis)}, records returned {len(records)}")


if __name__ == "__main__":
    main()
