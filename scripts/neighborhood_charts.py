"""Neighborhood median sale price and year-over-year change, drawn from all market sales.

Usage: <data_dir>/venv/Scripts/python.exe -I scripts/wicker_park_chart.py <data_dir>
Needs duckdb and matplotlib. Writes one image per neighborhood to public/ for the Area trends page.
Lincoln Park is the official community area. Other boundaries are the City of Chicago's neighborhood file, downloaded on each run.
"""
import collections, json, pathlib, statistics, sys, urllib.request
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

FIRST_YEAR = 2000
MIN_SALES = 10   # a year with fewer sales of a type is left blank
IDA_B_WELLS = 41.8757   # latitude of the street used as the South Loop's north edge
repo = pathlib.Path(__file__).resolve().parents[1]
db = duckdb.connect(str(pathlib.Path(sys.argv[1]) / "house.duckdb"), read_only=True)

with urllib.request.urlopen("https://data.cityofchicago.org/resource/y6yq-dbs2.geojson?$limit=200", timeout=120) as r:
    features = json.load(r)["features"]
def inside(neighborhood, x, y):
    geometry = next(f["geometry"] for f in features if f["properties"]["pri_neigh"] == neighborhood)
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    hit = False
    for polygon in polygons:
        for ring in polygon:
            for a, b in zip(ring, ring[1:]):
                if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                    hit = not hit
    return hit

latest = db.execute("SELECT max(sale_date) FROM matched_sales").fetchone()[0]
years = list(range(FIRST_YEAR, latest.year + 1))
sales = db.execute(f"""SELECT year(sale_date), sale_price, property_type, lat, lon, community_area FROM matched_sales
        WHERE is_market_sale AND property_type IN ('house','condo') AND NOT coalesce(is_parking_space, false)
          AND year(sale_date) >= {FIRST_YEAR}""").fetchall()

def draw(area, file, selected):
    prices = collections.defaultdict(list)
    for year, price, kind, *where in sales:
        if selected(*where):
            prices[year, "all"].append(price)
            prices[year, kind].append(price)
    median = {k: [statistics.median(prices[y, k]) if len(prices[y, k]) >= MIN_SALES else float("nan") for y in years] for k in ("all", "condo", "house")}

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]}, facecolor="#fcfcfb")
    # Push the two lower end labels apart when their lines finish close together.
    close = abs(median["all"][-1] - median["condo"][-1]) < 0.06 * max(max(v) for v in median.values())
    nudge = {"house": 0, "all": 6 if close else 0, "condo": -6 if close else 0}
    for key, name, color in (("house", "Houses", "#eda100"), ("all", "All homes", "#2a78d6"), ("condo", "Condos", "#1baf7a")):
        top.plot(years, median[key], color=color, lw=2, label=name)
        top.annotate(f"{name} ${median[key][-1] / 1000:,.0f}K", (years[-1], median[key][-1]), xytext=(6, nudge[key]), textcoords="offset points", va="center", fontsize=9)
    top.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v / 1000:,.0f}K"))
    top.set_ylim(0)
    top.legend(frameon=False, loc="upper left")
    top.set_title(f"{area} median sale price, {FIRST_YEAR}–{latest.year} ({latest.year} through {latest:%b} {latest.day})", loc="left")
    change = [(b / a - 1) * 100 for a, b in zip(median["all"], median["all"][1:])]
    bottom.bar(years[1:], change, width=0.7, color=["#2a78d6" if v >= 0 else "#e34948" for v in change])
    bottom.axhline(0, color="#62615c", lw=0.8)
    bottom.set_title("Year-over-year change, all homes", loc="left", fontsize=10)
    bottom.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:+.0f}%"))
    for axis in (top, bottom):
        axis.set_facecolor("#fcfcfb")
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", color="#e4e3df")
        axis.set_axisbelow(True)
    bottom.set_xlim(FIRST_YEAR - 0.7, latest.year + 4.5)
    bottom.set_xticks(range(FIRST_YEAR, latest.year + 1, 2))
    plt.tight_layout()
    for key in median:
        print(" ", key, "years blank:", [y for y, v in zip(years, median[key]) if v != v],
              "latest sales:", len(prices[years[-1], key]), "last 3:", median[key][-3:])
    (repo / "public").mkdir(exist_ok=True)
    plt.savefig(repo / "public" / file, dpi=130)
    print(area, years[-1], {k: v[-1] for k, v in median.items()}, "sales", len(prices[years[-1], "all"]))

draw("Wicker Park", "wicker-park.png", lambda lat, lon, _: lat is not None and inside("Wicker Park", lon, lat))
draw("West Loop", "west-loop.png", lambda lat, lon, _: lat is not None and inside("West Loop", lon, lat))
draw("Lincoln Park", "lincoln-park.png", lambda lat, lon, community: community == "LINCOLN PARK")
# The city file has no South Loop outline: Near South Side, plus the Loop south of Ida B. Wells Drive.
draw("South Loop", "south-loop.png", lambda lat, lon, community: community == "NEAR SOUTH SIDE"
     or (community == "LOOP" and lat is not None and lat < IDA_B_WELLS))
for name in ("Logan Square", "Andersonville", "Edgewater", "Irving Park", "Avondale"):
    draw(name, name.lower().replace(" ", "-") + ".png", lambda lat, lon, _, name=name: lat is not None and inside(name, lon, lat))
