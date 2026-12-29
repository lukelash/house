"""Build data/chicago.json from Zillow Research ZHVI CSVs.

Usage: python -I scripts/build_data.py <download_dir>
Downloads any file missing from <download_dir> (keep it outside the repo).
"""
import csv, json, pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://files.zillowstatic.com/research/public_csvs/zhvi/"
TAIL = "_tier_0.33_0.67_sm_sa_month.csv"
FILES = {
    "city.csv": "City_zhvi_uc_sfrcondo",
    "city_sfr.csv": "City_zhvi_uc_sfr",
    "city_condo.csv": "City_zhvi_uc_condo",
    "hood.csv": "Neighborhood_zhvi_uc_sfrcondo",
    "zip.csv": "Zip_zhvi_uc_sfrcondo",
}
src = pathlib.Path(sys.argv[1])
src.mkdir(parents=True, exist_ok=True)

def fetch(item):
    name, stem = item
    if not (src / name).exists():
        urllib.request.urlretrieve(BASE + stem + TAIL, src / name)

with ThreadPoolExecutor() as pool:
    list(pool.map(fetch, FILES.items()))

def rows(name):
    with open(src / name, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        months = [c for c in r.fieldnames if c[:2] == "20"]
        key = "RegionName" if name.startswith("city") else "City"
        found = [x for x in r if x[key] == "Chicago" and x["State"] == "IL"]
    return months, found

def num(v):
    return round(float(v)) if v else None

out = {"series": []}
for name, label in [("city.csv", "All homes"), ("city_sfr.csv", "Single-family"), ("city_condo.csv", "Condo / co-op")]:
    months, found = rows(name)
    assert len(found) == 1, (name, len(found))
    out.setdefault("months", [m[:7] for m in months])
    assert out["months"] == [m[:7] for m in months], name
    out["series"].append({"name": label, "values": [num(found[0][m]) for m in months]})

for key, name in [("neighborhoods", "hood.csv"), ("zips", "zip.csv")]:
    months, found = rows(name)
    assert months[-1][:7] == out["months"][-1], name
    out[key] = [
        {"name": x["RegionName"], "now": num(x[months[-1]]), "y1": num(x[months[-13]]),
         "y5": num(x[months[-61]]), "y10": num(x[months[-121]])}
        for x in found if x[months[-1]]
    ]

pathlib.Path("data/chicago.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
print(out["months"][0], out["months"][-1], len(out["neighborhoods"]), "neighborhoods", len(out["zips"]), "zips")
for s in out["series"]:
    print(s["name"], s["values"][-1], s["values"][-13])
