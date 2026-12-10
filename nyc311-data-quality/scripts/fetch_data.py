"""Download a reproducible sample of NYC 311 Service Requests from NYC Open Data.

Dataset: 311 Service Requests from 2010 to Present (Socrata id erm2-nwe9)
https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9

The raw file is written to data/ and is git-ignored. Nothing here is committed.
"""
import argparse
import pathlib
import requests

API = "https://data.cityofnewyork.us/resource/erm2-nwe9.csv"
COLUMNS = [
    "unique_key", "created_date", "closed_date", "agency", "agency_name",
    "complaint_type", "descriptor", "location_type", "incident_zip",
    "incident_address", "city", "status", "resolution_action_updated_date",
    "community_board", "borough", "open_data_channel_type",
    "latitude", "longitude",
]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2026-11-01T00:00:00")
    p.add_argument("--end", default="2026-11-08T00:00:00")
    p.add_argument("--limit", type=int, default=50000)
    p.add_argument("--out", default="data/nyc311_sample.csv")
    a = p.parse_args()

    params = {
        "$select": ",".join(COLUMNS),
        "$where": f"created_date >= '{a.start}' AND created_date < '{a.end}'",
        "$order": "created_date ASC, unique_key ASC",
        "$limit": a.limit,
    }
    r = requests.get(API, params=params, timeout=300)
    r.raise_for_status()
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(r.content)
    rows = r.text.count("\n") - 1
    print(f"Saved {rows:,} rows to {out} (window {a.start} to {a.end})")


if __name__ == "__main__":
    main()
