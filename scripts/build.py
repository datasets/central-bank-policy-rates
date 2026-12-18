"""Build central bank policy rates from the BIS bulk file (WS_CBPOL).

Source: https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip (one CSV,
about 480 MB unzipped, streamed here). Writes:

  data/monthly.csv  end-of-month policy rate, one row per country and month
  data/daily.csv    policy rate on each day, one row per country and day
  data/latest.csv   for central banks still reporting: the latest rate, the
                    rate a year earlier, and the date of the last change

Observations BIS marks missing are left out. Standard library only.
Run: python3 scripts/build.py [path/to/WS_CBPOL_csv_flat.zip]
"""
import csv
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from datetime import date, timedelta
from pathlib import Path

URL = "https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
ROOT = Path(__file__).resolve().parent.parent


def fetch(path=None):
    if path:
        return Path(path).read_bytes()
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def code_label(v):
    code, _, label = v.partition(": ")
    return code, label


def fmt(v):
    s = f"{float(v):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def main():
    raw = fetch(sys.argv[1] if len(sys.argv) > 1 else None)
    zf = zipfile.ZipFile(io.BytesIO(raw))
    name = next(n for n in zf.namelist() if n.endswith(".csv"))
    daily, monthly, names = [], [], {}
    with zf.open(name) as f:
        r = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
        h = next(r)
        col = {c.split(":")[0]: i for i, c in enumerate(h)}
        for row in r:
            value = row[col["OBS_VALUE"]].strip()
            if not value or value.lower() == "nan" or row[col["OBS_STATUS"]].startswith("M"):
                continue
            freq = row[col["FREQ"]][:1]
            area, label = code_label(row[col["REF_AREA"]])
            names[area] = label
            rec = (row[col["TIME_PERIOD"]], area, label, fmt(value))
            if freq == "D":
                daily.append(rec)
            elif freq == "M":
                monthly.append(rec)
    if len(daily) < 500000 or len(monthly) < 20000 or len(names) < 45:
        sys.exit(f"Too little data: {len(daily)} daily, {len(monthly)} monthly, {len(names)} areas")
    daily.sort(key=lambda x: (x[1], x[0]))
    monthly.sort(key=lambda x: (x[1], x[0]))

    # Latest rate, rate a year before, and the last change, from the daily series.
    latest = []
    by_area = {}
    for d, a, lab, v in daily:
        by_area.setdefault(a, []).append((d, v))
    newest = date.fromisoformat(max(d for d, *_ in daily))
    for a, obs in sorted(by_area.items()):
        last_date, last_v = obs[-1]
        # Only central banks still reporting (data within the last year);
        # the euro members' old rates and discontinued series stay in daily/monthly.
        if (newest - date.fromisoformat(last_date)).days > 365:
            continue
        year_ago = (date.fromisoformat(last_date) - timedelta(days=365)).isoformat()
        prior = [v for d, v in obs if d <= year_ago]
        changed = next((obs[i][0] for i in range(len(obs) - 1, 0, -1) if obs[i][1] != obs[i - 1][1]), "")
        latest.append((a, names[a], last_date, last_v, prior[-1] if prior else "", changed))

    out = ROOT / "data"
    for fname, rows, head in [
        ("daily.csv", daily, ["date", "country_code", "country", "rate"]),
        ("monthly.csv", monthly, ["date", "country_code", "country", "rate"]),
        ("latest.csv", latest, ["country_code", "country", "date", "rate", "rate_year_earlier", "last_change"]),
    ]:
        with open(out / fname, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)

    dp_path = ROOT / "datapackage.json"
    if dp_path.exists():
        dp = json.loads(dp_path.read_text())
        dp["sources"][0]["version"] = f"daily data to {max(d for d, *_ in daily)}; zip sha256 {hashlib.sha256(raw).hexdigest()}"
        dp_path.write_text(json.dumps(dp, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(daily)} daily, {len(monthly)} monthly rows, {len(names)} areas; latest {max(d for d, *_ in daily)}")


if __name__ == "__main__":
    main()
