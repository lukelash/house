"""Rewrite the column tables in docs/DATA_SCHEMA.md with readable names and descriptions.

Usage: <data_dir>/venv/Scripts/python.exe -I scripts/describe_schema.py <data_dir>
Columns and types come from house.duckdb. County descriptions come from the Cook County portal.
The text around each table is kept.
"""
import json, pathlib, re, sys, urllib.request
import duckdb

COUNTY = {"sales": "wvhk-k5uv", "houses": "x54s-btds", "condos": "3r7i-mrz4", "addresses": "3723-97qp",
          "assessed_values": "uzyt-m557", "parcel_universe": "pabr-t5kh"}

# Readable names: exact overrides first, then word by word.
NAMES = {
    "pin": "Parcel number", "pin10": "Parcel number (first 10 digits)", "year": "Tax year", "card": "Card (building) number", "cdu": "Condition, desirability and utility",
    "pin_is_multicard": "Multiple buildings on parcel", "pin_is_multiland": "Multiple land lines on parcel",
    "nbhd": "Assessor neighborhood", "doc_no": "Document number", "row_id": "Row ID", "mydec_deed_type": "State declaration deed type",
    "is_mydec_date": "Date from state declaration", "num_parcels_sale": "Parcels in sale", "tieback_key_pin": "Proration key parcel",
    "char_beds": "Bedrooms", "char_fbath": "Full bathrooms", "char_hbath": "Half bathrooms", "char_frpl": "Fireplaces", "char_apts": "Apartments",
    "char_type_resd": "Residence type", "char_cnst_qlty": "Construction quality", "char_tp_plan": "Design plan", "char_ncu": "Commercial units",
    "char_gar1_att": "Garage attached", "char_gar1_area": "Garage included in building area", "char_gar1_size": "Garage size", "char_gar1_cnst": "Garage construction",
    "env_flood_fema_sfha": "In FEMA flood hazard area", "env_flood_fs_factor": "Flood Factor score", "env_flood_fs_risk_direction": "Flood risk direction",
    "lon": "Longitude", "lat": "Latitude", "x_3435": "State plane X", "y_3435": "State plane Y",
}
WORDS = {"char": "", "prop": "Property", "bldg": "building", "sf": "square feet", "yrblt": "year built", "num": "number", "geoid": "ID", "tot": "total",
         "hie": "home improvement exemption", "fnsh": "finish", "bsmt": "basement", "ext": "exterior", "cnd": "condition", "fin": "finish", "cnst": "construction",
         "landlines": "land lines", "multicard": "multiple cards", "multiland": "multiple land lines", "multisale": "multi-parcel sale", "multisale.": "",
         "puma": "PUMA", "zcta": "ZIP area", "acs5": "ACS 5-year", "fema": "FEMA", "cmap": "CMAP", "nta": "no transit", "tif": "TIF", "dnl": "day-night level",
         "bool": "", "econ": "", "env": "", "misc": "", "pin": "parcel", "nbhd": "neighborhood", "no": "number", "id": "ID", "zip": "ZIP", "ohare": "O'Hare",
         "zipcode": "ZIP code", "1": "", "mailed": "mailed", "cook": "Cook County"}

def readable(col):
    if col in NAMES:
        return NAMES[col]
    text = " ".join(w for w in (WORDS.get(p, p) for p in col.split("_")) if w)
    return text[:1].upper() + text[1:]

OURS = {
    "pin": ("Parcel number", "14-digit county parcel number."),
    "row_id": ("Row ID", "County identifier for the sale row."),
    "doc_no": ("Document number", "Number of the recorded sale document."),
    "sale_date": ("Sale date", "Date the sale was recorded."),
    "sale_price": ("Sale price", "Price in dollars. One sale of several parcels may repeat the total on each."),
    "class": ("Property class", "Assessor class code."),
    "property_type": ("Property type", "condo (class 299), house (main single-family classes) or other."),
    "is_market_sale": ("Ordinary market sale", "At least $10,000 and not flagged by the county as multi-parcel, a non-market deed type, under $10,000 or a repeat within a year."),
    "address": ("Street address", "Property address."),
    "zip": ("ZIP code", "Property ZIP code, sometimes with the 4-digit extension."),
    "year_built": ("Year built", "From house or condo characteristics."),
    "living_sf": ("Interior square footage", "Building square feet for houses, unit square feet for condos. Lot size is not included."),
    "land_sf": ("Lot square footage", "Houses only."),
    "bedrooms": ("Bedrooms", "Number of bedrooms."),
    "full_baths": ("Full bathrooms", "Number of full bathrooms."),
    "half_baths": ("Half bathrooms", "Number of half bathrooms."),
    "cards": ("Cards", "Number of building records for a house parcel."),
    "is_parking_space": ("Parking space", "True when the condo unit is a parking space."),
    "characteristics_year": ("Characteristics year", "Tax year the characteristics were taken from."),
    "board_assessed": ("Board of Review assessed total", "Assessed value after Board of Review appeals. Assessed value is not market value."),
    "certified_assessed": ("Certified assessed total", "Assessed value certified by the Assessor. Assessed value is not market value."),
    "assessed_year": ("Assessment year", "Tax year of the assessed values."),
    "lat": ("Latitude", "Parcel latitude."), "lon": ("Longitude", "Parcel longitude."),
    "tax_code": ("Tax code", "Identifies the set of taxing districts."),
    "community_area": ("Community area", "Chicago community area name."),
    "ward": ("Ward", "Chicago ward number."),
    "fema_flood_area": ("FEMA flood hazard area", "Whether the parcel is in a FEMA special flood hazard area."),
    "metric": ("Measure", "Which Zillow measure; see the metrics table below."),
    "area_level": ("Area level", "metro, city, zip or neighborhood."),
    "region_id": ("Region ID", "The source's identifier for the area."),
    "region_name": ("Area name", "Metro, city, ZIP code or neighborhood name."),
    "month": ("Month", "Month the value describes (month end)."),
    "value": ("Value", "The measure's value, in the unit of that measure."),
}

# Redfin publishes no descriptions in its files, so these are our reading of its column headers.
REDFIN = {
    "last_updated": "Date Redfin last updated the row.", "frequency": "Monthly or Rolling 3 Months.", "period_begin": "First day of the period.",
    "period_end": "Last day of the period.", "seasonally_adjusted": "Whether seasonal effects were removed.", "metro": "Metro area of the neighborhood or ZIP.",
    "chicago_name_match": "Added by us: neighborhood name matches a Chicago neighborhood or community area. Approximate.",
    "homes_sold": "Homes sold in the period.", "median_sale_price_nsa": "Median sale price, not seasonally adjusted.",
    "median_days_on_market": "Median days listings were on the market.", "average_sale_to_list_ratio": "Average sale price as a percent of list price.",
    "share_sold_above_original_list": "Share of sales above the original list price.", "new_listings": "Homes newly listed.",
    "active_listings": "Listings active during the period.", "inventory": "Homes for sale.", "pending_sales": "Homes that went under contract.",
    "median_new_listing_price": "Median list price of new listings.", "median_new_listing_price_per_sq_ft": "Median list price per square foot of new listings.",
    "median_sale_price_per_sq_ft": "Median sale price per square foot.", "months_of_supply": "Months needed to sell the inventory at the current sales pace.",
    "percent_off_market_in_two_weeks": "Share of new listings under contract within two weeks.",
    "average_sale_to_original_list_ratio": "Average sale price as a percent of the original list price.",
    "share_sold_above_list": "Share of sales above list price.", "share_sold_below_list": "Share of sales below list price.",
    "share_sold_below_original_list": "Share of sales below the original list price.", "share_sold_at_list": "Share of sales at list price.",
    "share_sold_at_original_list": "Share of sales at the original list price.", "age_of_inventory": "Typical days current listings have been for sale.",
    "inventory_over_60_days": "Listings for sale more than 60 days.", "percent_inventory_over_60_days": "Share of inventory for sale more than 60 days.",
    "off_market_in_one_week": "Listings under contract within one week.", "percent_off_market_in_one_week": "Share of new listings under contract within one week.",
    "off_market_in_two_weeks": "Listings under contract within two weeks.",
}
UNITS = {"pct": ("%", "percent"), "usd": ("$", "dollars"), "ppts": ("percentage points", "percentage points"), "days": ("days", "days"), "months": ("months", "months")}

def redfin_column(col):
    if col in OURS:
        return OURS[col]
    base, unit, change = col, None, None
    last = base.rsplit("_", 1)[-1]
    if last in UNITS and base not in REDFIN:
        base, unit = base[: -len(last) - 1], last
    last = base.rsplit("_", 1)[-1]
    if last in ("mom", "yoy"):
        base, change = base[: -len(last) - 1], last
        # Change columns carry their own unit; the measure may still end in one.
    while base not in REDFIN and base.rsplit("_", 1)[-1] in UNITS:
        base = base.rsplit("_", 1)[0]
    text = REDFIN[base]
    name = base.replace("_nsa", " (not seasonally adjusted)").replace("_", " ").replace("sq ft", "square foot").capitalize()
    if change:
        ago = "a month" if change == "mom" else "a year"
        name += f", change from {ago} earlier"
        text = f"Change from {ago} earlier, in {UNITS[unit][1] if unit else 'units'}. Measure: {text[0].lower()}{text[1:]}"
    elif unit:
        name += f" ({UNITS[unit][0]})"
    return name, text

def cell(text):
    return re.sub(r"\s+", " ", text).replace("|", "\\|").strip()

db = duckdb.connect(str(pathlib.Path(sys.argv[1]) / "house.duckdb"), read_only=True)
doc = pathlib.Path(__file__).resolve().parent.parent / "docs" / "DATA_SCHEMA.md"
text = doc.read_text(encoding="utf-8")
missing = []
for table in ["matched_sales", *COUNTY, "zillow", "redfin"]:
    portal = {}
    if table in COUNTY:
        with urllib.request.urlopen(f"https://datacatalog.cookcountyil.gov/api/views/{COUNTY[table]}.json", timeout=120) as r:
            portal = {c["fieldName"]: c.get("description", "") for c in json.load(r)["columns"]}
    rows = ["| Column | Name | Type | Description |", "|---|---|---|---|"]
    for col, kind, *_ in db.execute(f"DESCRIBE {table}").fetchall():
        if table in COUNTY:
            name, about = readable(col), portal.get(col) or "No official description."
        else:
            name, about = redfin_column(col) if table == "redfin" else OURS[col]
        if about == "No official description.":
            missing.append(f"{table}.{col}")
        rows.append(f"| `{col}` | {cell(name)} | {kind} | {cell(about)} |")
    head = f"## `{table}`\n"
    start = text.index(head)
    end = text.find("\n## ", start + len(head))
    section = text[start:end]
    new, n = re.subn(r"\| Column \|[^\n]*\n(?:\|[^\n]*(?:\n|$))+", lambda _: "\n".join(rows) + "\n", section, count=1)
    assert n == 1, table
    text = text[:start] + new + text[end:]
note = ("Readable names are ours. County and Assessor descriptions are the county portal's own. "
        "`matched_sales`, `zillow` and `redfin` descriptions are ours; for `redfin` they are our reading of its column headers, not Redfin's definitions. "
        "Regenerate the tables with `scripts/describe_schema.py`.\n\n")
if note not in text:
    text = text.replace("## `matched_sales`", note + "## `matched_sales`", 1)
doc.write_text(text, encoding="utf-8")
print("columns without a description:", missing or "none")
