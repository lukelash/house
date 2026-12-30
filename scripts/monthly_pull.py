"""Monthly full refresh of Chicago sales, Assessor, Zillow and Redfin data into <data_dir>/house.duckdb.

Usage: <data_dir>/venv/Scripts/python.exe -I scripts/monthly_pull.py <data_dir>
Keep <data_dir> outside the repo. Everything is downloaded again each run, so revised,
new and removed county records are all reflected. The old database is replaced only
after every file's row count matches the county's. Rerunning on the same day resumes.
"""
import csv, datetime, gzip, json, pathlib, shutil, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import duckdb

API = "https://datacatalog.cookcountyil.gov/resource/"
CHICAGO = "township_code in('70','71','72','73','74','75','76','77')"
YEARS = range(1999, datetime.date.today().year + 1)
# table: (dataset id, filter, columns or None for all, split by year)
DATASETS = {
    "sales": ("wvhk-k5uv", CHICAGO, None, False),
    "houses": ("x54s-btds", CHICAGO, None, True),
    "condos": ("3r7i-mrz4", CHICAGO, None, True),
    # Owner and mailing names are left out on purpose.
    "addresses": ("3723-97qp", "upper(prop_address_city_name)='CHICAGO'",
                  "pin,pin10,year,prop_address_full,prop_address_city_name,prop_address_state,prop_address_zipcode_1", True),
    "assessed_values": ("uzyt-m557", CHICAGO, None, True),
    "parcel_universe": ("pabr-t5kh", CHICAGO, None, False),
}

ZILLOW = "https://files.zillowstatic.com/research/public_csvs/"
# metric: (file name after the area level, area levels Zillow publishes)
ALL_GEOS, NO_HOOD = ("Metro", "City", "Zip", "Neighborhood"), ("Metro", "City", "Zip")
ZILLOW_FILES = {
    "zhvi": ("zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month", ALL_GEOS),
    "zori": ("zori_uc_sfrcondomfr_sm_month", NO_HOOD),
    "median_sale_price": ("median_sale_price_uc_sfrcondo_sm_sa_month", ALL_GEOS),
    "sales_count_now": ("sales_count_now_uc_sfrcondo_month", ("Metro",)),
    "invt_fs": ("invt_fs_uc_sfrcondo_sm_month", ALL_GEOS),
    "new_listings": ("new_listings_uc_sfrcondo_sm_month", ALL_GEOS),
    "med_doz_pending": ("med_doz_pending_uc_sfrcondo_sm_month", ALL_GEOS),
    "median_sale_to_list": ("median_sale_to_list_uc_sfrcondo_sm_month", ALL_GEOS),
    "perc_listings_price_cut": ("perc_listings_price_cut_uc_sfrcondo_sm_month", ALL_GEOS),
}

# National files of several GB; only the Chicago rows are kept. Neighborhood rows name the metro, not the city.
REDFIN = "https://redfin-public-data.s3.us-west-2.amazonaws.com/redfin_data_center/housing_market/monthly/all_"
CHICAGO_METRO = "Chicago, IL metro area"
REDFIN_FILES = {  # file: (column, value to keep)
    "metros": ("REGION NAME", CHICAGO_METRO),
    "cities": ("REGION NAME", "Chicago, IL"),
    "neighborhoods": ("METRO", CHICAGO_METRO),
    "zips": ("METRO", CHICAGO_METRO),
}

root = pathlib.Path(sys.argv[1])
run = root / "raw" / datetime.date.today().isoformat()
run.mkdir(parents=True, exist_ok=True)
(root / "logs").mkdir(exist_ok=True)
logfile = open(root / "logs" / f"{run.name}.log", "a", encoding="utf-8")

def log(msg):
    line = f"{datetime.datetime.now():%H:%M:%S} {msg}"
    print(line, flush=True)
    print(line, file=logfile, flush=True)

def request(url):
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip", "User-Agent": "house-data-loader"})
    return urllib.request.urlopen(req, timeout=600)

def count(ds, where):
    with request(f"{API}{ds}.json?" + urllib.parse.urlencode({"$select": "count(*)", "$where": where})) as r:
        body = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)
    return int(json.loads(body)[0]["count"])

def rows_in(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1

def fetch(job):
    table, year = job
    ds, where, cols, _ = DATASETS[table]
    if year:
        where = f"year={year} AND {where}"
    name = f"{table}_{year or 'all'}"
    out, part = run / f"{name}.csv.gz", run / f"{name}.part"
    if out.exists():
        return True
    for attempt in range(1, 5):
        try:
            expected = count(ds, where)
            params = {"$where": where, "$limit": expected + 10000}
            if cols:
                params["$select"] = cols
            with request(f"{API}{ds}.csv?{urllib.parse.urlencode(params)}") as r:
                zipped = r.headers.get("Content-Encoding") == "gzip"
                with (open if zipped else gzip.open)(part, "wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
            got = rows_in(part)
            if got != expected:
                raise ValueError(f"{got} rows, county reports {expected}")
            part.replace(out)
            log(f"ok {name}: {got} rows")
            return True
        except Exception as e:
            log(f"attempt {attempt} {name}: {e}")
            time.sleep(30 * attempt)
    return False

def fetch_zillow(job):
    metric, geo = job
    name = f"zillow__{metric}__{geo}"
    out, part = run / f"{name}.csv.gz", run / f"{name}.part"
    if out.exists():
        return True
    for attempt in range(1, 5):
        try:
            url = f"{ZILLOW}{metric}/{geo}_{ZILLOW_FILES[metric][0]}.csv"
            req = urllib.request.Request(url, headers={"User-Agent": "house-data-loader"})
            with urllib.request.urlopen(req, timeout=600) as r, gzip.open(part, "wb") as f:
                size = 0
                while chunk := r.read(1 << 20):
                    f.write(chunk)
                    size += len(chunk)
                expected = int(r.headers.get("Content-Length") or size)
            if size != expected:
                raise ValueError(f"{size} bytes of {expected}")
            part.replace(out)
            log(f"ok {name}")
            return True
        except Exception as e:
            log(f"attempt {attempt} {name}: {e}")
            time.sleep(30 * attempt)
    return False

def fetch_redfin(level):
    name = f"redfin__{level}"
    out, part = run / f"{name}.csv.gz", run / f"{name}.part"
    if out.exists():
        return True
    column, value = REDFIN_FILES[level]
    for attempt in range(1, 5):
        try:
            req = urllib.request.Request(REDFIN + level + ".csv", headers={"User-Agent": "house-data-loader"})
            with urllib.request.urlopen(req, timeout=600) as r, gzip.open(part, "wt", encoding="utf-8", newline="") as f:
                expected = int(r.headers["Content-Length"])
                header = r.readline()
                size, kept = len(header), 0
                i = next(csv.reader([header.decode("utf-8")])).index(column)
                f.write(header.decode("utf-8"))
                for line in r:
                    size += len(line)
                    # Cheap test first: parsing every row of a national file is slow.
                    if b"Chicago" in line:
                        text = line.decode("utf-8")
                        if next(csv.reader([text]))[i] == value:
                            f.write(text)
                            kept += 1
            if size != expected:
                raise ValueError(f"{size} bytes of {expected}")
            if not kept:
                raise ValueError("no Chicago rows")
            part.replace(out)
            log(f"ok {name}: {kept} rows")
            return True
        except Exception as e:
            log(f"attempt {attempt} {name}: {e}")
            time.sleep(30 * attempt)
    return False

def load_redfin(db):
    """One wide table of all area levels; ZIPs are limited to those with Chicago parcels."""
    files = [(run / f"redfin__{level}.csv.gz").as_posix() for level in REDFIN_FILES]
    source = f"read_csv({files}, header=true, all_varchar=true, union_by_name=true)"
    text = {"REGION ID": "region_id", "REGION NAME": "region_name", "METRO": "metro", "FREQUENCY": "frequency"}
    columns = []
    for (col, *_) in db.execute(f"DESCRIBE SELECT * FROM {source}").fetchall():
        name = "_".join("".join(c if c.isalnum() else " " for c in col.lower().replace("%", "pct").replace("$", "usd")).split())
        if col == "REGION TYPE":
            columns.append(f'lower("{col}") AS area_level')
        elif col in text:
            columns.append(f'"{col}" AS {text[col]}')
        elif col in ("LAST UPDATED", "PERIOD BEGIN", "PERIOD END"):
            columns.append(f'try_cast("{col}" AS DATE) AS {name}')
        elif col == "IS SEASONALLY ADJUSTED":
            columns.append(f'try_cast("{col}" AS BOOLEAN) AS seasonally_adjusted')
        else:
            columns.append(f'try_cast("{col}" AS DOUBLE) AS "{name}"')
    db.execute(f"""CREATE TABLE redfin AS WITH r AS (SELECT {", ".join(columns)} FROM {source}),
        names AS (SELECT lower(region_name) AS n FROM zillow WHERE area_level = 'neighborhood'
                  UNION SELECT lower(chicago_community_area_name) FROM parcel_universe)
        SELECT *, CASE WHEN area_level = 'neighborhood' THEN lower(region_name) IN (SELECT n FROM names WHERE n IS NOT NULL) END AS chicago_name_match
        FROM r WHERE area_level <> 'zip' OR region_name IN (SELECT left(zip_code, 5) FROM parcel_universe WHERE zip_code IS NOT NULL)""")
    for row in db.execute("""SELECT area_level, count(*), count(DISTINCT region_id), count(DISTINCT region_id) FILTER (chicago_name_match),
            min(period_begin), max(period_begin) FROM redfin GROUP BY 1 ORDER BY 1""").fetchall():
        log("redfin %s: %d rows | %d areas | %d name-matched | %s to %s" % row)

def load_zillow(db):
    """One long table of the Chicago rows: a row per metric, area and month."""
    db.execute("CREATE TABLE zillow (metric VARCHAR, area_level VARCHAR, region_id VARCHAR, region_name VARCHAR, month DATE, value DOUBLE)")
    for metric, (_, geos) in ZILLOW_FILES.items():
        for geo in geos:
            path = (run / f"zillow__{metric}__{geo}.csv.gz").as_posix()
            where = {"Metro": "RegionName = 'Chicago, IL'", "City": "RegionName = 'Chicago' AND State = 'IL'"}.get(geo, "City = 'Chicago' AND State = 'IL'")
            added = db.execute(f"""INSERT INTO zillow
                SELECT '{metric}', '{geo.lower()}', RegionID, RegionName, month::DATE, try_cast(value AS DOUBLE)
                FROM (UNPIVOT (SELECT * FROM read_csv('{path}', header=true, all_varchar=true) WHERE {where})
                      ON COLUMNS('^[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}$') INTO NAME month VALUE value)
                WHERE try_cast(value AS DOUBLE) IS NOT NULL""").fetchone()[0]
            log(f"zillow {metric} {geo.lower()}: {added} Chicago values")
    if not db.execute("SELECT count(*) FROM zillow WHERE metric = 'zhvi' AND area_level = 'city'").fetchone()[0]:
        raise ValueError("no Chicago rows in the Zillow home value file")

def build(db_path):
    db_path.unlink(missing_ok=True)
    db = duckdb.connect(str(db_path))
    db.execute("SET memory_limit='4GB'")
    db.execute("SET threads=4")
    db.execute("SET preserve_insertion_order=false")
    db.execute(f"SET temp_directory='{(root / 'tmp').as_posix()}'")
    for table in DATASETS:
        files = (run / f"{table}_*.csv.gz").as_posix()
        # Text first, so PINs keep leading zeros; then fix the types used for joins and maths.
        db.execute(f"CREATE TABLE {table} AS SELECT * REPLACE (lpad(pin, 14, '0') AS pin, try_cast(year AS DOUBLE)::INTEGER AS year) "
                   f"FROM read_csv('{files}', header=true, all_varchar=true, union_by_name=true, quote='\"', escape='\"')")
        log(f"loaded {table}: {db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]} rows")
    load_zillow(db)
    load_redfin(db)
    num = lambda c: f"try_cast({c} AS DOUBLE)"
    # One row per parcel and year, then the year closest to each sale's year.
    db.execute(f"""CREATE TEMP TABLE house_year AS SELECT pin, year, count(*) AS cards, min({num('char_yrblt')}) AS year_built,
        sum({num('char_bldg_sf')}) AS building_sf, max({num('char_land_sf')}) AS land_sf, sum({num('char_beds')}) AS bedrooms,
        sum({num('char_fbath')}) AS full_baths, sum({num('char_hbath')}) AS half_baths FROM houses WHERE pin IN (SELECT pin FROM sales) GROUP BY pin, year""")
    db.execute(f"""CREATE TEMP TABLE condo_year AS SELECT pin, year, min({num('char_yrblt')}) AS year_built,
        max({num('char_unit_sf')}) AS unit_sf, max({num('char_bedrooms')}) AS bedrooms, max({num('char_full_baths')}) AS full_baths,
        max({num('char_half_baths')}) AS half_baths, bool_or(try_cast(is_parking_space AS BOOLEAN)) AS is_parking_space
        FROM condos WHERE pin IN (SELECT pin FROM sales) GROUP BY pin, year""")
    db.execute("CREATE TEMP TABLE keys AS SELECT DISTINCT pin, year FROM sales")
    # Filter by class here: a one-sided condition in the join below makes it extremely slow.
    db.execute("CREATE TEMP TABLE house_keys AS SELECT DISTINCT pin, year FROM sales WHERE class IS DISTINCT FROM '299'")
    db.execute("CREATE TEMP TABLE condo_keys AS SELECT DISTINCT pin, year FROM sales WHERE class = '299'")
    db.execute("""CREATE TEMP TABLE address_year AS SELECT pin, year, prop_address_full, prop_address_zipcode_1
        FROM addresses WHERE pin IN (SELECT pin FROM sales)""")
    db.execute("""CREATE TEMP TABLE value_year AS SELECT pin, year, board_tot, certified_tot FROM assessed_values WHERE pin IN (SELECT pin FROM sales)""")
    for name, source, keys in [("h", "house_year", "house_keys"), ("c", "condo_year", "condo_keys"), ("a", "address_year", "keys"), ("v", "value_year", "keys")]:
        db.execute(f"""CREATE TEMP TABLE near_{name} AS SELECT k.pin, k.year,
            arg_min(t, abs(t.year - k.year) * 2 + (t.year > k.year)::INTEGER) AS r
            FROM {keys} k JOIN {source} t ON t.pin = k.pin GROUP BY k.pin, k.year""")
    db.execute(f"""CREATE TABLE matched_sales AS SELECT
        s.pin, s.row_id, s.doc_no, try_cast(s.sale_date AS TIMESTAMP)::DATE AS sale_date, {num('s.sale_price')} AS sale_price, s.class,
        CASE WHEN s.class = '299' THEN 'condo'
             WHEN s.class IN ('202','203','204','205','206','207','208','209','210','211','212','234','278','295') THEN 'house'
             ELSE 'other' END AS property_type,
        coalesce({num('s.sale_price')} >= 10000 AND NOT try_cast(s.is_multisale AS BOOLEAN)
            AND NOT try_cast(s.sale_filter_deed_type AS BOOLEAN) AND NOT try_cast(s.sale_filter_less_than_10k AS BOOLEAN)
            AND NOT try_cast(s.sale_filter_same_sale_within_365 AS BOOLEAN), false) AS is_market_sale,
        a.r.prop_address_full AS address, a.r.prop_address_zipcode_1 AS zip,
        coalesce(h.r.year_built, c.r.year_built) AS year_built, coalesce(h.r.building_sf, c.r.unit_sf) AS living_sf, h.r.land_sf,
        coalesce(h.r.bedrooms, c.r.bedrooms) AS bedrooms, coalesce(h.r.full_baths, c.r.full_baths) AS full_baths,
        coalesce(h.r.half_baths, c.r.half_baths) AS half_baths, h.r.cards, c.r.is_parking_space,
        coalesce(h.r.year, c.r.year) AS characteristics_year,
        {num('v.r.board_tot')} AS board_assessed, {num('v.r.certified_tot')} AS certified_assessed, v.r.year AS assessed_year,
        {num('u.lat')} AS lat, {num('u.lon')} AS lon, u.tax_code, u.chicago_community_area_name AS community_area, u.ward_num AS ward,
        u.env_flood_fema_sfha AS fema_flood_area
        FROM sales s
        LEFT JOIN near_h h ON h.pin = s.pin AND h.year = s.year
        LEFT JOIN near_c c ON c.pin = s.pin AND c.year = s.year
        LEFT JOIN near_a a ON a.pin = s.pin AND a.year = s.year
        LEFT JOIN near_v v ON v.pin = s.pin AND v.year = s.year
        LEFT JOIN (SELECT * FROM parcel_universe QUALIFY row_number() OVER (PARTITION BY pin ORDER BY year DESC) = 1) u ON u.pin = s.pin""")
    matched, sales = (db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("matched_sales", "sales"))
    if matched != sales:
        raise ValueError(f"matched_sales has {matched} rows but sales has {sales}")
    for row in db.execute("""SELECT property_type, count(*), count(address), count(year_built), count(living_sf) FILTER (living_sf > 0),
            count(bedrooms) FILTER (bedrooms > 0), count(lat) FROM matched_sales WHERE is_market_sale GROUP BY 1 ORDER BY 1""").fetchall():
        log("market sales %s: %d | address %d | year built %d | size %d | bedrooms %d | location %d" % row)
    log(f"latest sale date: {db.execute('SELECT max(sale_date) FROM matched_sales').fetchone()[0]}")
    db.close()

jobs = [(t, y) for t, d in DATASETS.items() for y in (YEARS if d[3] else [None])]
log(f"downloading {len(jobs)} files")
with ThreadPoolExecutor(6) as pool:
    results = list(pool.map(fetch, jobs))
    results += pool.map(fetch_zillow, [(m, g) for m, (_, geos) in ZILLOW_FILES.items() for g in geos])
    results += pool.map(fetch_redfin, REDFIN_FILES)
if not all(results):
    log(f"FAILED: {results.count(False)} files incomplete; database left unchanged")
    sys.exit(1)
new, live = root / "house.duckdb.new", root / "house.duckdb"
build(new)
new.replace(live)
# Keep this run's downloads and the previous one.
for old in sorted(p for p in (root / "raw").iterdir() if p.is_dir() and p.name[:2] == "20")[:-2]:
    shutil.rmtree(old)
log(f"FINISHED: {live} ({live.stat().st_size >> 20} MB)")
