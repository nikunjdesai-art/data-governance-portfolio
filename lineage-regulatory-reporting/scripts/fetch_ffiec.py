"""Download the public FFIEC Call Report bulk file (all schedules, one quarter) and
write clean tab-separated copies of the four schedules this project uses.

Source: FFIEC Central Data Repository, public bulk download
https://cdr.ffiec.gov/public/PWS/DownloadBulkData.aspx  (no login, public data)
"""
import csv, io, pathlib, re, sys, zipfile
import requests

URL = "https://cdr.ffiec.gov/public/PWS/DownloadBulkData.aspx"
PERIOD = sys.argv[1] if len(sys.argv) > 1 else "09/30/2026"
RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
WANTED = {"POR": "Bulk POR", "RC": "Schedule RC ", "RI": "Schedule RI ", "RCRI": "Schedule RCRI "}


def form_fields(html):
    return dict(re.findall(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', html))


def download(period):
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (data-governance-portfolio; public data)"
    f = form_fields(s.get(URL, timeout=60).text)
    base = {k: f[k] for k in ("__VIEWSTATE", "__VIEWSTATEGENERATOR")}
    base.update({"__EVENTARGUMENT": "", "__LASTFOCUS": "",
                 "ctl00$MainContentHolder$ListBox1": "ReportingSeriesSinglePeriod",
                 "ctl00$MainContentHolder$FormatType": "TSVRadioButton"})
    r = s.post(URL, data={**base, "__EVENTTARGET": "ctl00$MainContentHolder$ListBox1"}, timeout=60)
    dates = dict((label, val) for val, label in re.findall(r'<option[^>]*value="(\d+)"[^>]*>([\d/]+)<', r.text))
    if period not in dates:
        raise SystemExit(f"Period {period} not offered. Available: {list(dates)[:8]}")
    f = form_fields(r.text)
    base.update({k: f[k] for k in ("__VIEWSTATE", "__VIEWSTATEGENERATOR")})
    r = s.post(URL, data={**base, "__EVENTTARGET": "",
                          "ctl00$MainContentHolder$DatesDropDownList": dates[period],
                          "ctl00$MainContentHolder$TabStrip1$Download_0": "Download"}, timeout=600)
    if "zip" not in r.headers.get("content-disposition", ""):
        raise SystemExit("FFIEC did not return a zip file")
    return zipfile.ZipFile(io.BytesIO(r.content))


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    z = download(PERIOD)
    for key, marker in WANTED.items():
        name = next(n for n in z.namelist() if marker in n)
        rows = list(csv.reader(io.TextIOWrapper(z.open(name), encoding="latin-1"), delimiter="\t"))
        header = [h.strip().strip('"') for h in rows[0]]
        body = rows[1:] if key == "POR" else rows[2:]  # schedule files carry a 2nd row of item captions
        if key != "POR":  # keep the MDRM captions for the data dictionary
            with open(RAW / f"{key}_captions.tsv", "w", newline="") as fh:
                csv.writer(fh, delimiter="\t").writerows(zip(header, rows[1]))
        with open(RAW / f"{key}.tsv", "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t")
            w.writerow(header)
            w.writerows(r[: len(header)] for r in body if r and r[0].strip())
        print(f"{key}: {name} -> {len(body)} rows")


if __name__ == "__main__":
    main()
