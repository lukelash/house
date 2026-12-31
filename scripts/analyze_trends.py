"""Which Chicago areas' prices grew faster than the city's, over any window of 3+ years.

Usage: <data_dir>/venv/Scripts/python.exe -I scripts/analyze_trends.py <data_dir>
Needs duckdb and numpy. Writes <data_dir>/analysis/: report.html, index.csv, windows.csv,
and data/area_trends.json in the repo for the site (area-level figures only).
The method is described in the report itself (see METHOD below).
"""
import collections, csv, datetime, html, json, math, pathlib, sys
import duckdb
import numpy as np

FIRST_YEAR = 2000          # 1999 has only a few hundred sales
MIN_WINDOW = 3             # years
MIN_ENDS = 20              # repeat-sale pair ends an area needs in both the start and end year
THRESHOLD = 0.02           # growth above the city, per year
MIN_HOLD_DAYS = 365
MAX_RATIO = 5.0            # later price / earlier price, either direction
MAX_UP, MAX_DOWN = 0.50, -0.40   # yearly price change of one home
MAX_SIZE_CHANGE = 0.10     # houses: recorded square footage
PERIODS = [(2000, 2006, "Boom"), (2006, 2012, "Crash"), (2012, 2019, "Recovery"), (2019, None, "Since 2019")]

data = pathlib.Path(sys.argv[1])
out = data / "analysis"
out.mkdir(exist_ok=True)
db = duckdb.connect(str(data / "house.duckdb"), read_only=True)

# ---------- sales and pairs ----------
funnel = []
def step(label, n):
    funnel.append((label, n))
    print(f"{n:>10,}  {label}")

step("Sale records in the database", db.execute("SELECT count(*) FROM matched_sales").fetchone()[0])
step("Ordinary (market) sales of houses and condos", db.execute(
    "SELECT count(*) FROM matched_sales WHERE is_market_sale AND property_type IN ('house','condo')").fetchone()[0])
rows = db.execute(f"""
    SELECT m.pin, m.property_type, m.sale_date, m.sale_price, m.community_area,
           CASE WHEN left(m.zip, 3) = '606' THEN left(m.zip, 5) END, m.living_sf
    FROM matched_sales m
    LEFT JOIN (SELECT DISTINCT pin, doc_no FROM sales WHERE mydec_deed_type = 'Judicial Sale') j ON j.pin = m.pin AND j.doc_no = m.doc_no
    WHERE m.is_market_sale AND m.property_type IN ('house','condo') AND NOT coalesce(m.is_parking_space, false)
      AND j.pin IS NULL AND year(m.sale_date) >= {FIRST_YEAR}
    ORDER BY m.pin, m.sale_date, m.sale_price""").fetchall()
step(f"After removing parking spaces, judicial sales and sales before {FIRST_YEAR}", len(rows))
latest = max(r[2] for r in rows)
last_year = latest.year
years = list(range(FIRST_YEAR, last_year + 1))
col = {y: i for i, y in enumerate(years)}

def make_pairs(min_hold=MIN_HOLD_DAYS, max_ratio=MAX_RATIO, max_up=MAX_UP, max_down=MAX_DOWN):
    pairs, drop = [], collections.Counter()
    for a, b in zip(rows, rows[1:]):
        if a[0] != b[0] or a[1] != b[1]:
            continue
        drop["all"] += 1
        days = (b[2] - a[2]).days
        if days < min_hold:
            drop["short"] += 1
            continue
        ratio = b[3] / a[3]
        yearly = ratio ** (365.25 / days) - 1
        if not (1 / max_ratio <= ratio <= max_ratio) or not (max_down <= yearly <= max_up):
            drop["extreme"] += 1
            continue
        if a[1] == "house" and a[6] and b[6] and abs(b[6] / a[6] - 1) > MAX_SIZE_CHANGE:
            drop["size"] += 1
            continue
        pairs.append((b[1], a[2].year, b[2].year, math.log(ratio), b[4], b[5]))
    return pairs, drop

pairs, drop = make_pairs()
step("Consecutive sale pairs of the same parcel", drop["all"])
step("  removed: resold within a year", drop["short"])
step("  removed: extreme price change", drop["extreme"])
step("  removed: house square footage changed over 10%", drop["size"])
step("Repeat-sale pairs used", len(pairs))
step("  of which in the same calendar year (carry no information for a yearly index)", sum(p[1] == p[2] for p in pairs))
pairs = [p for p in pairs if p[1] != p[2]]

# ---------- repeat-sales index ----------
def index(group):
    """Weighted repeat-sales regression (Case-Shiller style). Returns log index, covariance and pair ends per year."""
    y = np.array([p[3] for p in group])
    x = np.zeros((len(group), len(years)))
    i = np.arange(len(group))
    start = np.array([col[p[1]] for p in group])
    end = np.array([col[p[2]] for p in group])
    x[i, start] -= 1
    x[i, end] += 1
    ends = np.bincount(np.concatenate([start, end]), minlength=len(years))
    used = [k for k in range(1, len(years)) if ends[k]]   # first year is the base
    x = x[:, used]
    gap = (end - start).astype(float)
    first = np.linalg.lstsq(x, y, rcond=None)[0]
    squared = (y - x @ first) ** 2
    # Error variance grows with the time between the two sales.
    slope, intercept = np.polyfit(gap, squared, 1)
    var = np.maximum(intercept + max(slope, 0) * gap, squared.mean() * 0.1)
    xw = x / var[:, None]
    inv = np.linalg.pinv(xw.T @ x)
    beta = inv @ (xw.T @ y)
    resid = y - x @ beta
    scale = float(resid @ (resid / var)) / max(len(group) - len(used), 1)
    full = np.full(len(years), np.nan)
    cov = np.zeros((len(years), len(years)))
    full[0] = 0 if ends[0] else np.nan
    for a, k in enumerate(used):
        full[k] = beta[a]
        for b, m in enumerate(used):
            cov[k, m] = inv[a, b] * scale
    return full, cov, ends

def growth(beta, s, e):
    return math.exp((beta[e] - beta[s]) / (e - s)) - 1

windows = [(s, e) for s in range(len(years)) for e in range(s + MIN_WINDOW, len(years))]
TYPES, GEOS = ("house", "condo"), (("community", 4, "Community area"), ("zip", 5, "ZIP code"))
city, result, index_rows = {}, {}, []
for t in TYPES:
    mine = [p for p in pairs if p[0] == t]
    city[t] = index(mine)
    for k, y in enumerate(years):
        index_rows.append((t, "city", "Chicago", y, round(100 * math.exp(city[t][0][k]), 2), int(city[t][2][k])))
    for geo, at, _ in GEOS:
        groups = collections.defaultdict(list)
        for p in mine:
            if p[at]:
                groups[p[at]].append(p)
        areas = {}
        for name, group in sorted(groups.items()):
            if len(group) < 100:
                continue
            beta, cov, ends = index(group)
            values = []
            for s, e in windows:
                if ends[s] < MIN_ENDS or ends[e] < MIN_ENDS:
                    values.append(None)
                    continue
                g = growth(beta, s, e)
                diff = g - growth(city[t][0], s, e)
                se = (1 + g) * math.sqrt(max(cov[s, s] + cov[e, e] - 2 * cov[s, e], 0)) / (e - s)
                # 1 = clearly ahead, -1 = clearly behind, 0 = not clearly different by the threshold.
                flag = 1 if diff >= THRESHOLD and diff - 1.96 * se > 0 else -1 if diff <= -THRESHOLD and diff + 1.96 * se < 0 else 0
                values.append((round(diff * 100, 2), round(se * 100, 2), flag, round(g * 100, 2)))
            if any(values):
                areas[name] = values
                for k, y in enumerate(years):
                    if not math.isnan(beta[k]):
                        index_rows.append((t, geo, name, y, round(100 * math.exp(beta[k]), 2), int(ends[k])))
        result[f"{t}|{geo}"] = areas
        print(f"{t} {geo}: {len(areas)} areas with at least one usable window")

with open(out / "index.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["property_type", "area_level", "area", "year", f"index_{FIRST_YEAR}_100", "pair_ends"])
    w.writerows(index_rows)
with open(out / "windows.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["property_type", "area_level", "area", "start_year", "end_year", "growth_pct_per_year", "minus_city_points", "std_error_points", "flag"])
    for key, areas in result.items():
        t, geo = key.split("|")
        for name, values in areas.items():
            for (s, e), v in zip(windows, values):
                if v:
                    w.writerow([t, geo, name, years[s], years[e], v[3], v[0], v[1], v[2]])

# ---------- how much the filter choices matter (community areas) ----------
VARIANTS = [("Looser price-change limits (ratio 1/10 to 10, -60% to +100% a year)", dict(max_ratio=10, max_up=1.0, max_down=-0.6)),
            ("Tighter price-change limits (ratio 1/3 to 3, -30% to +30% a year)", dict(max_ratio=3, max_up=0.3, max_down=-0.3)),
            ("Only homes held 2 years or more", dict(min_hold=730))]
sensitivity = []
for label, settings in VARIANTS:
    other, _ = make_pairs(**settings)
    for t in TYPES:
        mine = [p for p in other if p[0] == t and p[1] != p[2]]
        whole = index(mine)[0]
        groups = collections.defaultdict(list)
        for p in mine:
            if p[4]:
                groups[p[4]].append(p)
        flagged = kept = reversed_ = 0
        gaps = []
        for name, values in result[f"{t}|community"].items():
            beta = index(groups[name])[0]
            for (s, e), v in zip(windows, values):
                if not v or math.isnan(beta[s]) or math.isnan(beta[e]):
                    continue
                diff = (growth(beta, s, e) - growth(whole, s, e)) * 100
                gaps.append(abs(diff - v[0]))
                if v[2]:
                    flagged += 1
                    kept += diff * v[2] >= THRESHOLD * 100
                    reversed_ += diff * v[2] < 0
        sensitivity.append([label, t, f"{flagged:,}", f"{kept / flagged:.0%}", f"{reversed_ / flagged:.1%}", f"{np.median(gaps):.1f}"])
        print(sensitivity[-1])

# ---------- validation ----------
checks = {}
# Against median sale prices, and against Zillow home values by ZIP.
medians = {}
for t, z, y, m, n in db.execute("""SELECT property_type, left(zip,5), year(sale_date), median(sale_price), count(*) FROM matched_sales
        WHERE is_market_sale AND property_type IN ('house','condo') AND left(zip,3)='606' AND NOT coalesce(is_parking_space,false) GROUP BY 1,2,3""").fetchall():
    if n >= 30:
        medians[t, z, y] = m
zillow = dict(((z, y), v) for z, y, v in db.execute(
    "SELECT region_name, year(month), avg(value) FROM zillow WHERE metric='zhvi' AND area_level='zip' GROUP BY 1,2 HAVING count(*) >= 10").fetchall())
spans = [(col[s], col[e if e else last_year - 1]) for s, e, _ in PERIODS]
def compare(t, other):
    ours, theirs = [], []
    for name, values in result[f"{t}|zip"].items():
        for s, e in spans:
            v = values[windows.index((s, e))] if (s, e) in windows else None
            a, b = other(name, years[s]), other(name, years[e])
            if v and a and b:
                ours.append(v[3])
                theirs.append(((b / a) ** (1 / (e - s)) - 1) * 100)
    d = np.abs(np.array(ours) - np.array(theirs))
    return (len(ours), float(np.corrcoef(ours, theirs)[0, 1]), float(np.median(d)), float(np.percentile(d, 90))) if len(ours) > 2 else None
for t in TYPES:
    checks[t, "median sale price"] = compare(t, lambda z, y, t=t: medians.get((t, z, y)))
    checks[t, "Zillow home value"] = compare(t, lambda z, y: zillow.get((z, y)))
for k, v in checks.items():
    print("check", k, v)

# ---------- coverage figures for the report ----------
coverage = db.execute("""SELECT property_type, count(*), avg((community_area IS NULL)::INT), avg((zip IS NULL OR left(zip,3)<>'606')::INT)
    FROM matched_sales WHERE is_market_sale AND property_type IN ('house','condo') GROUP BY 1 ORDER BY 1""").fetchall()
parcels = len({(r[0]) for r in rows})
repeat_parcels = len({a[0] for a, b in zip(rows, rows[1:]) if a[0] == b[0]})
partial = latest < datetime.date(last_year, 12, 31)

esc = html.escape
def table(head, body):
    return "<div class='scroll'><table><thead><tr>" + "".join(f"<th>{esc(str(h))}</th>" for h in head) + "</tr></thead><tbody>" + "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>"

def signed(v):
    return f"{v:+.1f}"

# Fixed periods: areas clearly ahead or behind.
period_html = ""
for t in TYPES:
    for s, e, label in PERIODS:
        e = e or last_year - 1
        k = windows.index((col[s], col[e]))
        have = [(n, v[k]) for n, v in result[f"{t}|community"].items() if v[k]]
        ahead = sorted([x for x in have if x[1][2] == 1], key=lambda x: -x[1][0])
        behind = sorted([x for x in have if x[1][2] == -1], key=lambda x: x[1][0])
        city_g = growth(city[t][0], col[s], col[e]) * 100
        fmt = lambda xs: ", ".join(f"{esc(n.title())} ({signed(v[0])} ±{1.96 * v[1]:.1f})" for n, v in xs[:8]) or "none"
        period_html += (f"<h3>{t.title()}s · {label}, {s} to {e}</h3><p>City: {signed(city_g)}% a year. {len(have)} community areas had enough data: "
                        f"{len(ahead)} clearly ahead, {len(behind)} clearly behind.</p><p><b>Ahead:</b> {fmt(ahead)}</p><p><b>Behind:</b> {fmt(behind)}</p>")

# Strongest and weakest stretch per community area.
stretch_html = ""
for t in TYPES:
    body = []
    for name, values in result[f"{t}|community"].items():
        have = [(v, years[s], years[e]) for (s, e), v in zip(windows, values) if v]
        cells = [esc(name.title())]
        for flag, pick in ((1, max), (-1, min)):
            clear = [x for x in have if x[0][2] == flag]
            if clear:
                v, s, e = pick(clear, key=lambda x: x[0][0])
                cells += [f"{s}–{e}", f"{signed(v[0])} ±{1.96 * v[1]:.1f}"]
            else:
                cells += ["none", ""]
        body.append(cells)
    stretch_html += f"<h3>{t.title()}s</h3>" + table(["Community area", "Strongest window", "Points a year vs city", "Weakest window", "Points a year vs city"], body)

check_rows = [[t, against, v[0], f"{v[1]:.2f}", f"{v[2]:.1f}", f"{v[3]:.1f}"] for (t, against), v in checks.items() if v]
city_rows = [[y] + [f"{100 * math.exp(city[t][0][k]):.0f}" for t in TYPES] for k, y in enumerate(years)]

METHOD = f"""
<h2>Methodology</h2>
<ol>
<li><b>Source.</b> Cook County Assessor parcel sales for Chicago, joined to Assessor characteristics, addresses and parcel locations (the <code>matched_sales</code> table). Sales through {latest:%B %d, %Y}.</li>
<li><b>Sales kept.</b> At least $10,000 and not flagged by the county as a multi-parcel sale, a non-market deed type, under $10,000 or a repeat within 365 days. Parking spaces and sales recorded as judicial sales are removed. Houses and condos are analyzed separately; other property types are excluded.</li>
<li><b>Pairs.</b> Consecutive kept sales of the same parcel. A pair is removed if the two sales are under {MIN_HOLD_DAYS} days apart, the price ratio is outside 1/{MAX_RATIO:g} to {MAX_RATIO:g}, the change is above +{MAX_UP:.0%} or below {MAX_DOWN:.0%} a year, or a house's recorded square footage changed by more than {MAX_SIZE_CHANGE:.0%}. Pairs within one calendar year are not used.</li>
<li><b>Index.</b> For each area, a repeat-sales regression of the log price ratio on calendar-year indicators (Bailey–Muth–Nourse), reweighted so that pairs further apart count less (the Case–Shiller idea, with error variance linear in years between sales). Base year {FIRST_YEAR} = 100.</li>
<li><b>Growth.</b> For a window from year s to year e: (index_e / index_s)^(1/(e−s)) − 1. Index values are yearly averages, so a window runs from the middle of one year to the middle of another, approximately.</li>
<li><b>Comparison.</b> Area growth minus citywide growth for the same property type, in percentage points a year. The city includes the area itself.</li>
<li><b>Flag.</b> "Clearly ahead" means at least {THRESHOLD * 100:g} points a year above the city <i>and</i> the 95% interval of the difference excludes zero. "Clearly behind" is the mirror image. The interval uses the area's regression error only and ignores the city's.</li>
<li><b>Windows.</b> Every pair of years at least {MIN_WINDOW} apart, from {FIRST_YEAR} to {last_year}. A window is shown only if the area has at least {MIN_ENDS} pair ends in both its start and end year, and at least 100 pairs overall.</li>
<li><b>Areas.</b> Community areas come from the parcel's current location record. ZIP codes come from the parcel address; only 606xx codes are used.</li>
<li><b>Prices are nominal.</b> Inflation is not removed. It largely cancels in the comparison with the city, but not in the growth rates themselves.</li>
</ol>
<h2>Assumptions</h2>
<ul>
<li>A home is the same product at both sales, apart from what the filters catch.</li>
<li>Homes that sold twice represent the price movement of all homes in their area.</li>
<li>The county's flags correctly separate market sales from other transfers.</li>
<li>Current parcel locations apply to past sales.</li>
<li>The threshold ({THRESHOLD * 100:g} points), the {MIN_WINDOW}-year minimum and the filter limits are choices, not facts. Different values would change which areas are flagged.</li>
<li>The fixed periods (boom, crash, recovery, since 2019) are dates chosen by hand, not detected from the data.</li>
</ul>
<h2>Gaps</h2>
<ul>
<li><b>Renovation and teardowns.</b> Condo renovations are invisible, and house renovations that do not change recorded square footage are too. In areas with much remodeling, growth is likely overstated.</li>
<li><b>New construction</b> counts only once it has sold twice.</li>
<li><b>Most homes are not in the index.</b> {repeat_parcels:,} of {parcels:,} parcels with a kept sale had more than one.</li>
<li><b>Distressed sales are only partly removed.</b> Bank-owned resales and short sales with ordinary deeds remain, which affects the crash and recovery years most.</li>
<li><b>Missing location.</b> {"; ".join(f"{t}s: {nc:.1%} of market sales have no community area and {nz:.1%} no 606xx ZIP" for t, _, nc, nz in coverage)}. These are left out of that level. The missing records are probably not random (retired parcels are one cause).</li>
<li><b>Incomplete recent data.</b> Sales reach the county late{f", and {last_year} is not a full year" if partial else ""}. Treat windows ending in {last_year} or {last_year - 1} as provisional.</li>
<li><b>Before {FIRST_YEAR}</b> there is almost no data.</li>
<li><b>Chance results.</b> Thousands of area and window combinations are tested with no multiple-testing correction, so some flags will be chance. Overlapping windows are not independent evidence.</li>
<li><b>Sharp turns</b> within a year are averaged away.</li>
<li><b>Not explained.</b> The report shows where prices grew faster, not why.</li>
</ul>
"""

# ---------- summary for the site: area-level figures and the method, no sales or parcels ----------
site = pathlib.Path(__file__).resolve().parents[1] / "data" / "area_trends.json"
trust = ("<h2>How far to trust the index</h2><p>Growth by ZIP over the four fixed periods (ending " + str(last_year - 1) +
         "), compared with two other measures. Differences are in points a year.</p>" +
         table(["Type", "Compared with", "ZIP-periods", "Correlation", "Median gap", "90th percentile gap"],
               [[t, against, v[0], f"{v[1]:.2f}", f"{v[2]:.1f}", f"{v[3]:.1f}"] for (t, against), v in checks.items() if v]) +
         "<h2>How much the filter choices matter</h2><p>Community-area results recomputed with other filters. "
         "\"Still 2+ points\" is the share of flagged windows whose gap to the city stays at least 2 points in the same direction.</p>" +
         table(["Change", "Type", "Flagged windows", "Still 2+ points", "Direction reversed", "Median shift, points"], sensitivity) +
         "<h2>Records at each step</h2>" + table(["Step", "Records"], [[esc(a), f"{b:,}"] for a, b in funnel]))
site.write_text(json.dumps({"latest": f"{latest:%B %d, %Y}", "years": years, "minWindow": MIN_WINDOW,
    "city": {t: [round(100 * math.exp(v), 1) for v in city[t][0]] for t in TYPES},
    "data": result, "notes": METHOD + trust}, separators=(",", ":")), encoding="utf-8")
print("wrote", site, f"{site.stat().st_size >> 10} KB")

payload = json.dumps({"years": years, "windows": windows, "data": result}, separators=(",", ":")).replace("</", "<\\/")
page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chicago price growth by area</title>
<style>
:root{color-scheme:light dark;--bg:#fcfcfb;--ink:#0b0b0b;--mute:#62615c;--line:#e4e3df;--mid:#f0efec;--up:#2a78d6;--down:#e34948}
@media(prefers-color-scheme:dark){:root{--bg:#1a1a19;--ink:#fff;--mute:#c3c2b7;--line:#383835;--mid:#383835;--up:#3987e5;--down:#e66767}}
body{font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--ink);max-width:1100px;margin:0 auto;padding:24px 20px 60px}
h2{margin-top:36px}.muted{color:var(--mute)}
.scroll{max-height:460px;overflow:auto;margin:8px 0}table{border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:13px}
th,td{border-bottom:1px solid var(--line);padding:3px 10px;text-align:right;white-space:nowrap}th{position:sticky;top:0;background:var(--bg)}
th:first-child,td:first-child{text-align:left}
#heat td.c{width:22px;min-width:22px;padding:0;height:18px;border:1px solid var(--bg)}
select{font:inherit;margin-right:14px}.key i{display:inline-block;width:14px;height:12px;margin:0 4px 0 14px;vertical-align:middle}
</style></head><body>
<h1>Where Chicago home prices grew faster than the city</h1>
<p class="muted">Generated __DATE__ from sales through __LATEST__. Read the methodology, assumptions and gaps below before relying on any figure.</p>

<h2>Pick a window</h2>
<p><select id="t" aria-label="Property type"><option value="house">Houses</option><option value="condo">Condos</option></select>
<select id="g" aria-label="Area level"><option value="community">Community areas</option><option value="zip">ZIP codes</option></select>
<label>From <select id="s"></select></label><label>to <select id="e"></select></label></p>
<p id="note" class="muted"></p><div id="rank"></div>

<h2>When each area beat or trailed the city</h2>
<p class="muted">Each cell is the 3-year window ending in that year, for the property type and area level picked above. Hover for the figures. Blank means not enough data.</p>
<p class="key"><i style="background:var(--down);margin-left:0"></i>trails the city<i style="background:var(--mid)"></i>about the same<i style="background:var(--up)"></i>beats the city (full color at 5 points a year or more)</p>
<div class="scroll" id="heat"></div>

<h2>Fixed periods, community areas</h2>
<p class="muted">Points a year above or below the city, with the 95% interval. Up to 8 of each, largest first.</p>
__PERIODS__
<h2>Strongest and weakest window for each community area</h2>
<p class="muted">Only clearly-ahead and clearly-behind windows count. Choosing the most extreme of many windows overstates the gap; short windows are the most affected.</p>
__STRETCH__
<h2>How far to trust the index</h2>
<p>Growth by ZIP over the four fixed periods (ending __END__), compared with two other measures. Differences are in points a year.</p>
__CHECKS__
<p class="muted">Neither is ground truth: median prices shift with the mix of homes sold, and Zillow's values are model estimates covering houses and condos together.</p>
<h3>Citywide index (__FIRST__ = 100)</h3>
__CITY__
__METHOD__
<h2>How much the filter choices matter</h2>
<p>The community-area results recomputed with other filters. "Still 2+ points" is the share of flagged windows whose gap to the city stays at least 2 points in the same direction.</p>
__SENS__
<h2>Records at each step</h2>
__FUNNEL__
<script>
const D=__DATA__, Y=D.years, $=id=>document.getElementById(id);
const key=()=>D.data[$("t").value+"|"+$("g").value];
const title=n=>n.toLowerCase().replace(/\\b\\w/g,c=>c.toUpperCase()).replace("Ohare","O'Hare");
const at=new Map(D.windows.map((w,i)=>[w[0]+"-"+w[1],i]));
const sign=v=>(v>0?"+":"")+v.toFixed(1);
for(const id of ["s","e"]) Y.forEach((y,i)=>$(id).add(new Option(y,i)));
$("s").value=Y.indexOf(2019); $("e").value=Y.length-2;
function rank(){
  const s=+$("s").value,e=+$("e").value,i=at.get(s+"-"+e);
  if(i===undefined){$("note").textContent="Choose an end year at least 3 years after the start year.";$("rank").innerHTML="";return}
  const all=Object.entries(key()), have=all.filter(([,v])=>v[i]).sort((a,b)=>b[1][i][0]-a[1][i][0]);
  $("note").textContent=`${have.length} areas have enough data; ${all.length-have.length} listed areas do not.`;
  $("rank").innerHTML="<div class='scroll'><table><thead><tr><th>Area</th><th>Growth a year</th><th>Vs city, points</th><th>95% interval</th><th>Result</th></tr></thead><tbody>"+
    have.map(([n,v])=>{const [d,se,f,g]=v[i];return `<tr><td>${title(n)}</td><td>${sign(g)}%</td><td>${sign(d)}</td><td>${sign(d-1.96*se)} to ${sign(d+1.96*se)}</td><td>${f>0?"▲ clearly ahead":f<0?"▼ clearly behind":"not clear"}</td></tr>`}).join("")+"</tbody></table></div>";
}
function heat(){
  const ends=Y.map((y,i)=>i).slice(3);
  $("heat").innerHTML="<table><thead><tr><th>Area</th>"+ends.map(i=>`<th style="padding:0 1px">${String(Y[i]).slice(2)}</th>`).join("")+"</tr></thead><tbody>"+
    Object.entries(key()).map(([n,v])=>`<tr><td>${title(n)}</td>`+ends.map(e=>{const x=v[at.get((e-3)+"-"+e)];
      if(!x) return "<td class='c'></td>";
      const p=Math.min(Math.abs(x[0])/5,1)*100;
      return `<td class="c" style="background:color-mix(in srgb,var(--${x[0]>0?"up":"down"}) ${p}%,var(--mid))" title="${title(n)}, ${Y[e-3]}–${Y[e]}: ${sign(x[0])} ±${(1.96*x[1]).toFixed(1)} points a year vs city"></td>`}).join("")+"</tr>").join("")+"</tbody></table>";
}
$("t").onchange=$("g").onchange=()=>{rank();heat()};
$("s").onchange=$("e").onchange=rank;
rank();heat();
</script></body></html>"""
for mark, value in {
    "__DATE__": f"{datetime.date.today():%B %d, %Y}", "__LATEST__": f"{latest:%B %d, %Y}", "__PERIODS__": period_html, "__STRETCH__": stretch_html,
    "__END__": str(last_year - 1), "__FIRST__": str(FIRST_YEAR), "__METHOD__": METHOD,
    "__CHECKS__": table(["Type", "Compared with", "ZIP-periods", "Correlation", "Median gap", "90th percentile gap"], check_rows),
    "__SENS__": table(["Change", "Type", "Flagged windows", "Still 2+ points", "Direction reversed", "Median shift, points"], sensitivity),
    "__CITY__": table(["Year", "Houses", "Condos"], city_rows),
    "__FUNNEL__": table(["Step", "Records"], [[esc(a), f"{b:,}"] for a, b in funnel]),
    "__DATA__": payload,
}.items():
    page = page.replace(mark, value)
(out / "report.html").write_text(page, encoding="utf-8")
print("wrote", out / "report.html", f"{(out / 'report.html').stat().st_size >> 10} KB")
for t in TYPES:
    for s, e, label in PERIODS:
        k = windows.index((col[s], col[e or last_year - 1]))
        have = sorted(((n, v[k]) for n, v in result[f"{t}|community"].items() if v[k]), key=lambda x: -x[1][0])
        print(t, label, "city %.1f" % (growth(city[t][0], col[s], col[e or last_year - 1]) * 100),
              "| ahead", sum(v[2] == 1 for _, v in have), [(n, v[0]) for n, v in have[:4] if v[2] == 1],
              "| behind", sum(v[2] == -1 for _, v in have), [(n, v[0]) for n, v in have[-3:] if v[2] == -1], "| of", len(have))
