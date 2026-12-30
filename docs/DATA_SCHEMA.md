# Data schema

The database is `house.duckdb`, kept on the owner's computer in `../house-data`, outside this repository. It is rebuilt in full each month.

`pin` is the 14-digit parcel number stored as text; `pin10` is its first 10 digits. County source columns are stored as text except `pin` and `year`, so cast before doing arithmetic.

## `matched_sales`

- **Source:** Built by `scripts/monthly_pull.py`
- **One row is:** one parcel in a sale
- **Notes:** Start here. `is_market_sale` marks ordinary sales. Characteristics, address and assessed value come from the year closest to the sale year (`characteristics_year`, `assessed_year`).

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `row_id` | VARCHAR |
| `doc_no` | VARCHAR |
| `sale_date` | DATE |
| `sale_price` | DOUBLE |
| `class` | VARCHAR |
| `property_type` | VARCHAR |
| `is_market_sale` | BOOLEAN |
| `address` | VARCHAR |
| `zip` | VARCHAR |
| `year_built` | DOUBLE |
| `living_sf` | DOUBLE |
| `land_sf` | DOUBLE |
| `bedrooms` | DOUBLE |
| `full_baths` | DOUBLE |
| `half_baths` | DOUBLE |
| `cards` | BIGINT |
| `is_parking_space` | BOOLEAN |
| `characteristics_year` | INTEGER |
| `board_assessed` | DOUBLE |
| `certified_assessed` | DOUBLE |
| `assessed_year` | INTEGER |
| `lat` | DOUBLE |
| `lon` | DOUBLE |
| `tax_code` | VARCHAR |
| `community_area` | VARCHAR |
| `ward` | VARCHAR |
| `fema_flood_area` | VARCHAR |

## `sales`

- **Source:** Cook County Assessor, Parcel Sales (`wvhk-k5uv`)
- **One row is:** one parcel in a sale
- **Notes:** Join on `pin`, `year`. Includes buyer and seller names. Recent months are incomplete because sales arrive late.

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `year` | INTEGER |
| `township_code` | VARCHAR |
| `nbhd` | VARCHAR |
| `class` | VARCHAR |
| `sale_date` | VARCHAR |
| `is_mydec_date` | VARCHAR |
| `sale_price` | VARCHAR |
| `doc_no` | VARCHAR |
| `deed_type` | VARCHAR |
| `mydec_deed_type` | VARCHAR |
| `seller_name` | VARCHAR |
| `is_multisale` | VARCHAR |
| `num_parcels_sale` | VARCHAR |
| `buyer_name` | VARCHAR |
| `sale_type` | VARCHAR |
| `sale_filter_same_sale_within_365` | VARCHAR |
| `sale_filter_less_than_10k` | VARCHAR |
| `sale_filter_deed_type` | VARCHAR |
| `row_id` | VARCHAR |

## `houses`

- **Source:** Assessor, Single and Multi-Family Improvement Characteristics (`x54s-btds`)
- **One row is:** one building card per parcel per year
- **Notes:** Join on `pin`, `year`. A parcel can have several cards.

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `year` | INTEGER |
| `card` | VARCHAR |
| `class` | VARCHAR |
| `township_code` | VARCHAR |
| `tieback_key_pin` | VARCHAR |
| `tieback_proration_rate` | VARCHAR |
| `card_proration_rate` | VARCHAR |
| `cdu` | VARCHAR |
| `pin_is_multicard` | VARCHAR |
| `pin_num_cards` | VARCHAR |
| `pin_is_multiland` | VARCHAR |
| `pin_num_landlines` | VARCHAR |
| `char_yrblt` | VARCHAR |
| `char_bldg_sf` | VARCHAR |
| `char_land_sf` | VARCHAR |
| `char_beds` | VARCHAR |
| `char_rooms` | VARCHAR |
| `char_fbath` | VARCHAR |
| `char_hbath` | VARCHAR |
| `char_frpl` | VARCHAR |
| `char_type_resd` | VARCHAR |
| `char_cnst_qlty` | VARCHAR |
| `char_apts` | VARCHAR |
| `char_attic_fnsh` | VARCHAR |
| `char_gar1_att` | VARCHAR |
| `char_gar1_area` | VARCHAR |
| `char_gar1_size` | VARCHAR |
| `char_gar1_cnst` | VARCHAR |
| `char_attic_type` | VARCHAR |
| `char_bsmt` | VARCHAR |
| `char_ext_wall` | VARCHAR |
| `char_heat` | VARCHAR |
| `char_repair_cnd` | VARCHAR |
| `char_bsmt_fin` | VARCHAR |
| `char_roof_cnst` | VARCHAR |
| `char_use` | VARCHAR |
| `char_site` | VARCHAR |
| `char_ncu` | VARCHAR |
| `char_renovation` | VARCHAR |
| `char_porch` | VARCHAR |
| `char_air` | VARCHAR |
| `char_tp_plan` | VARCHAR |
| `row_id` | VARCHAR |

## `condos`

- **Source:** Assessor, Residential Condominium Unit Characteristics (`3r7i-mrz4`)
- **One row is:** one unit per year
- **Notes:** Join on `pin`, `year`. Unit size and bedrooms are often blank.

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `pin10` | VARCHAR |
| `card` | VARCHAR |
| `year` | INTEGER |
| `class` | VARCHAR |
| `township_code` | VARCHAR |
| `tieback_key_pin` | VARCHAR |
| `tieback_proration_rate` | VARCHAR |
| `card_proration_rate` | VARCHAR |
| `char_yrblt` | VARCHAR |
| `char_building_sf` | VARCHAR |
| `char_unit_sf` | VARCHAR |
| `char_bedrooms` | VARCHAR |
| `char_full_baths` | VARCHAR |
| `char_half_baths` | VARCHAR |
| `char_building_non_units` | VARCHAR |
| `char_building_pins` | VARCHAR |
| `char_land_sf` | VARCHAR |
| `cdu` | VARCHAR |
| `pin_is_multiland` | VARCHAR |
| `pin_num_landlines` | VARCHAR |
| `bldg_is_mixed_use` | VARCHAR |
| `is_parking_space` | VARCHAR |
| `is_common_area` | VARCHAR |
| `row_id` | VARCHAR |

## `addresses`

- **Source:** Assessor, Parcel Addresses (`3723-97qp`)
- **One row is:** one parcel per year
- **Notes:** Join on `pin`, `year`. Owner and mailing names are not downloaded. Filtered to city name Chicago.

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `pin10` | VARCHAR |
| `year` | INTEGER |
| `prop_address_full` | VARCHAR |
| `prop_address_city_name` | VARCHAR |
| `prop_address_state` | VARCHAR |
| `prop_address_zipcode_1` | VARCHAR |

## `assessed_values`

- **Source:** Assessor, Assessed Values (`uzyt-m557`)
- **One row is:** one parcel per year
- **Notes:** Join on `pin`, `year`. `mailed_`, `certified_` and `board_` are successive stages.

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `year` | INTEGER |
| `class` | VARCHAR |
| `township_code` | VARCHAR |
| `township_name` | VARCHAR |
| `nbhd` | VARCHAR |
| `mailed_bldg` | VARCHAR |
| `mailed_land` | VARCHAR |
| `mailed_tot` | VARCHAR |
| `mailed_hie` | VARCHAR |
| `certified_bldg` | VARCHAR |
| `certified_land` | VARCHAR |
| `certified_tot` | VARCHAR |
| `certified_hie` | VARCHAR |
| `board_bldg` | VARCHAR |
| `board_land` | VARCHAR |
| `board_tot` | VARCHAR |
| `board_hie` | VARCHAR |
| `row_id` | VARCHAR |

## `parcel_universe`

- **Source:** Assessor, Parcel Universe, current (`pabr-t5kh`)
- **One row is:** one parcel
- **Notes:** Join on `pin`. Retired parcels are absent, so some older sales have no location.

| Column | Type |
|---|---|
| `pin` | VARCHAR |
| `pin10` | VARCHAR |
| `year` | INTEGER |
| `class` | VARCHAR |
| `triad_name` | VARCHAR |
| `triad_code` | VARCHAR |
| `township_name` | VARCHAR |
| `township_code` | VARCHAR |
| `nbhd_code` | VARCHAR |
| `tax_code` | VARCHAR |
| `zip_code` | VARCHAR |
| `lon` | VARCHAR |
| `lat` | VARCHAR |
| `x_3435` | VARCHAR |
| `y_3435` | VARCHAR |
| `census_block_group_geoid` | VARCHAR |
| `census_block_geoid` | VARCHAR |
| `census_congressional_district_geoid` | VARCHAR |
| `census_congressional_district_num` | VARCHAR |
| `census_county_subdivision_geoid` | VARCHAR |
| `census_place_geoid` | VARCHAR |
| `census_puma_geoid` | VARCHAR |
| `census_school_district_elementary_geoid` | VARCHAR |
| `census_school_district_secondary_geoid` | VARCHAR |
| `census_school_district_unified_geoid` | VARCHAR |
| `census_state_representative_geoid` | VARCHAR |
| `census_state_representative_num` | VARCHAR |
| `census_state_senate_geoid` | VARCHAR |
| `census_state_senate_num` | VARCHAR |
| `census_tract_geoid` | VARCHAR |
| `census_zcta_geoid` | VARCHAR |
| `census_data_year` | VARCHAR |
| `census_acs5_congressional_district_geoid` | VARCHAR |
| `census_acs5_congressional_district_num` | VARCHAR |
| `census_acs5_county_subdivision_geoid` | VARCHAR |
| `census_acs5_place_geoid` | VARCHAR |
| `census_acs5_puma_geoid` | VARCHAR |
| `census_acs5_school_district_elementary_geoid` | VARCHAR |
| `census_acs5_school_district_secondary_geoid` | VARCHAR |
| `census_acs5_school_district_unified_geoid` | VARCHAR |
| `census_acs5_state_representative_geoid` | VARCHAR |
| `census_acs5_state_representative_num` | VARCHAR |
| `census_acs5_state_senate_geoid` | VARCHAR |
| `census_acs5_state_senate_num` | VARCHAR |
| `census_acs5_tract_geoid` | VARCHAR |
| `census_acs5_data_year` | VARCHAR |
| `cook_board_of_review_district_num` | VARCHAR |
| `cook_board_of_review_district_data_year` | VARCHAR |
| `cook_commissioner_district_num` | VARCHAR |
| `cook_commissioner_district_data_year` | VARCHAR |
| `cook_judicial_district_num` | VARCHAR |
| `cook_judicial_district_data_year` | VARCHAR |
| `cook_municipality_num` | VARCHAR |
| `cook_municipality_name` | VARCHAR |
| `cook_municipality_data_year` | VARCHAR |
| `ward_num` | VARCHAR |
| `ward_chicago_data_year` | VARCHAR |
| `ward_evanston_data_year` | VARCHAR |
| `chicago_community_area_num` | VARCHAR |
| `chicago_community_area_name` | VARCHAR |
| `chicago_community_area_data_year` | VARCHAR |
| `chicago_industrial_corridor_num` | VARCHAR |
| `chicago_industrial_corridor_name` | VARCHAR |
| `chicago_industrial_corridor_data_year` | VARCHAR |
| `chicago_police_district_num` | VARCHAR |
| `chicago_police_district_data_year` | VARCHAR |
| `econ_coordinated_care_area_num` | VARCHAR |
| `econ_coordinated_care_area_data_year` | VARCHAR |
| `econ_enterprise_zone_num` | VARCHAR |
| `econ_enterprise_zone_data_year` | VARCHAR |
| `econ_industrial_growth_zone_num` | VARCHAR |
| `econ_industrial_growth_zone_data_year` | VARCHAR |
| `econ_qualified_opportunity_zone_num` | VARCHAR |
| `econ_qualified_opportunity_zone_data_year` | VARCHAR |
| `econ_central_business_district_num` | VARCHAR |
| `econ_central_business_district_data_year` | VARCHAR |
| `env_flood_fema_sfha` | VARCHAR |
| `env_flood_fema_data_year` | VARCHAR |
| `env_flood_fs_factor` | VARCHAR |
| `env_flood_fs_risk_direction` | VARCHAR |
| `env_flood_fs_data_year` | VARCHAR |
| `env_ohare_noise_contour_no_buffer_bool` | VARCHAR |
| `env_ohare_noise_contour_half_mile_buffer_bool` | VARCHAR |
| `env_ohare_noise_contour_data_year` | VARCHAR |
| `env_airport_noise_dnl` | VARCHAR |
| `env_airport_noise_data_year` | VARCHAR |
| `school_elementary_district_geoid` | VARCHAR |
| `school_elementary_district_name` | VARCHAR |
| `school_secondary_district_geoid` | VARCHAR |
| `school_secondary_district_name` | VARCHAR |
| `school_unified_district_geoid` | VARCHAR |
| `school_unified_district_name` | VARCHAR |
| `school_school_year` | VARCHAR |
| `school_data_year` | VARCHAR |
| `tax_municipality_num` | VARCHAR |
| `tax_municipality_name` | VARCHAR |
| `tax_school_elementary_district_num` | VARCHAR |
| `tax_school_elementary_district_name` | VARCHAR |
| `tax_school_secondary_district_num` | VARCHAR |
| `tax_school_secondary_district_name` | VARCHAR |
| `tax_school_unified_district_num` | VARCHAR |
| `tax_school_unified_district_name` | VARCHAR |
| `tax_community_college_district_num` | VARCHAR |
| `tax_community_college_district_name` | VARCHAR |
| `tax_fire_protection_district_num` | VARCHAR |
| `tax_fire_protection_district_name` | VARCHAR |
| `tax_library_district_num` | VARCHAR |
| `tax_library_district_name` | VARCHAR |
| `tax_park_district_num` | VARCHAR |
| `tax_park_district_name` | VARCHAR |
| `tax_sanitation_district_num` | VARCHAR |
| `tax_sanitation_district_name` | VARCHAR |
| `tax_special_service_area_num` | VARCHAR |
| `tax_special_service_area_name` | VARCHAR |
| `tax_tif_district_num` | VARCHAR |
| `tax_tif_district_name` | VARCHAR |
| `tax_data_year` | VARCHAR |
| `access_cmap_walk_id` | VARCHAR |
| `access_cmap_walk_nta_score` | VARCHAR |
| `access_cmap_walk_total_score` | VARCHAR |
| `access_cmap_walk_data_year` | VARCHAR |
| `misc_subdivision_id` | VARCHAR |
| `misc_subdivision_data_year` | VARCHAR |
| `row_id` | VARCHAR |

## `zillow`

- **Source:** Zillow Research public CSVs, Chicago rows only
- **One row is:** one metric, area and month
- **Notes:** No parcel key. Match on ZIP (`area_level='zip'`, `region_name`) and month. `metro` rows cover the whole metro area.

| Column | Type |
|---|---|
| `metric` | VARCHAR |
| `area_level` | VARCHAR |
| `region_id` | VARCHAR |
| `region_name` | VARCHAR |
| `month` | DATE |
| `value` | DOUBLE |

## Zillow metrics in `zillow.metric`

| Metric | Meaning | Area levels | From | To |
|---|---|---|---|---|
| `invt_fs` | Homes for sale | city, metro, neighborhood, zip | 2018-03 | 2026-11 |
| `med_doz_pending` | Median days to pending | city, metro, neighborhood, zip | 2018-03 | 2026-11 |
| `median_sale_price` | Median sale price | city, metro, neighborhood, zip | 2018-08 | 2026-10 |
| `median_sale_to_list` | Median sale-to-list ratio | city, metro, neighborhood, zip | 2018-03 | 2026-10 |
| `new_listings` | New listings | city, metro, neighborhood, zip | 2018-03 | 2026-11 |
| `perc_listings_price_cut` | Share of listings with a price cut | city, metro, neighborhood, zip | 2018-03 | 2026-11 |
| `sales_count_now` | Sales count | metro | 2008-02 | 2026-11 |
| `zhvi` | Typical home value | city, metro, neighborhood, zip | 2000-03 | 2026-11 |
| `zori` | Typical rent | city, metro, zip | 2015-01 | 2026-11 |

## `redfin`

Redfin Data Center market figures, one row per area and period, from January 2012. Source files: `redfin_data_center/housing_market/monthly/all_{metros,cities,neighborhoods,zips}.csv`.

- `metro` rows are monthly, in two versions (`seasonally_adjusted`). The `_nsa` price columns are empty in the adjusted rows.
- `city`, `neighborhood` and `zip` rows are rolling 3-month figures, one starting each month: `period_begin` to `period_end`.
- `city` is Chicago only. `zip` is limited to ZIP codes that have Chicago parcels, some of which extend into suburbs.
- `neighborhood` covers the whole Chicago metro area, because Redfin does not give the city. `chicago_name_match` is true when the name matches a Zillow Chicago neighborhood or a county community area. It is approximate: a suburb can share a name, and many Chicago neighborhoods may not match.
- `_mom` and `_yoy` columns are changes from a month and a year earlier. `_pct` is percent, `_ppts` percentage points.
- Join ZIP rows to `matched_sales` on `region_name = left(zip, 5)` and the month.

| Column | Type |
|---|---|
| `last_updated` | DATE |
| `frequency` | VARCHAR |
| `period_begin` | DATE |
| `period_end` | DATE |
| `region_id` | VARCHAR |
| `area_level` | VARCHAR |
| `region_name` | VARCHAR |
| `seasonally_adjusted` | BOOLEAN |
| `homes_sold` | DOUBLE |
| `homes_sold_mom_pct` | DOUBLE |
| `homes_sold_yoy_pct` | DOUBLE |
| `median_sale_price_nsa_usd` | DOUBLE |
| `median_sale_price_nsa_mom_pct` | DOUBLE |
| `median_sale_price_nsa_yoy_pct` | DOUBLE |
| `median_days_on_market_days` | DOUBLE |
| `median_days_on_market_mom_days` | DOUBLE |
| `median_days_on_market_yoy_days` | DOUBLE |
| `average_sale_to_list_ratio_pct` | DOUBLE |
| `average_sale_to_list_ratio_mom_ppts` | DOUBLE |
| `average_sale_to_list_ratio_yoy_ppts` | DOUBLE |
| `share_sold_above_original_list_pct` | DOUBLE |
| `share_sold_above_original_list_mom_ppts` | DOUBLE |
| `share_sold_above_original_list_yoy_ppts` | DOUBLE |
| `new_listings` | DOUBLE |
| `new_listings_mom_pct` | DOUBLE |
| `new_listings_yoy_pct` | DOUBLE |
| `active_listings` | DOUBLE |
| `active_listings_mom_pct` | DOUBLE |
| `active_listings_yoy_pct` | DOUBLE |
| `inventory` | DOUBLE |
| `inventory_mom_pct` | DOUBLE |
| `inventory_yoy_pct` | DOUBLE |
| `pending_sales` | DOUBLE |
| `pending_sales_mom_pct` | DOUBLE |
| `pending_sales_yoy_pct` | DOUBLE |
| `median_new_listing_price_usd` | DOUBLE |
| `median_new_listing_price_mom_pct` | DOUBLE |
| `median_new_listing_price_yoy_pct` | DOUBLE |
| `median_new_listing_price_per_sq_ft_usd` | DOUBLE |
| `median_new_listing_price_per_sq_ft_mom_pct` | DOUBLE |
| `median_new_listing_price_per_sq_ft_yoy_pct` | DOUBLE |
| `median_sale_price_per_sq_ft_usd` | DOUBLE |
| `median_sale_price_per_sq_ft_mom_pct` | DOUBLE |
| `median_sale_price_per_sq_ft_yoy_pct` | DOUBLE |
| `months_of_supply` | DOUBLE |
| `months_of_supply_mom_months` | DOUBLE |
| `months_of_supply_yoy_months` | DOUBLE |
| `percent_off_market_in_two_weeks_pct` | DOUBLE |
| `percent_off_market_in_two_weeks_mom_ppts` | DOUBLE |
| `percent_off_market_in_two_weeks_yoy_ppts` | DOUBLE |
| `average_sale_to_original_list_ratio_pct` | DOUBLE |
| `average_sale_to_original_list_ratio_mom_ppts` | DOUBLE |
| `average_sale_to_original_list_ratio_yoy_ppts` | DOUBLE |
| `share_sold_above_list_pct` | DOUBLE |
| `share_sold_above_list_mom_ppts` | DOUBLE |
| `share_sold_above_list_yoy_ppts` | DOUBLE |
| `share_sold_below_list_pct` | DOUBLE |
| `share_sold_below_list_mom_ppts` | DOUBLE |
| `share_sold_below_list_yoy_ppts` | DOUBLE |
| `share_sold_below_original_list_pct` | DOUBLE |
| `share_sold_below_original_list_mom_ppts` | DOUBLE |
| `share_sold_below_original_list_yoy_ppts` | DOUBLE |
| `share_sold_at_list_pct` | DOUBLE |
| `share_sold_at_list_mom_ppts` | DOUBLE |
| `share_sold_at_list_yoy_ppts` | DOUBLE |
| `share_sold_at_original_list_pct` | DOUBLE |
| `share_sold_at_original_list_mom_ppts` | DOUBLE |
| `share_sold_at_original_list_yoy_ppts` | DOUBLE |
| `age_of_inventory_days` | DOUBLE |
| `age_of_inventory_mom_days` | DOUBLE |
| `age_of_inventory_yoy_days` | DOUBLE |
| `inventory_over_60_days` | DOUBLE |
| `inventory_over_60_days_mom_pct` | DOUBLE |
| `inventory_over_60_days_yoy_pct` | DOUBLE |
| `percent_inventory_over_60_days_pct` | DOUBLE |
| `percent_inventory_over_60_days_mom_ppts` | DOUBLE |
| `percent_inventory_over_60_days_yoy_ppts` | DOUBLE |
| `off_market_in_one_week` | DOUBLE |
| `off_market_in_one_week_mom_pct` | DOUBLE |
| `off_market_in_one_week_yoy_pct` | DOUBLE |
| `percent_off_market_in_one_week_pct` | DOUBLE |
| `percent_off_market_in_one_week_mom_ppts` | DOUBLE |
| `percent_off_market_in_one_week_yoy_ppts` | DOUBLE |
| `off_market_in_two_weeks` | DOUBLE |
| `off_market_in_two_weeks_mom_pct` | DOUBLE |
| `off_market_in_two_weeks_yoy_pct` | DOUBLE |
| `metro` | VARCHAR |
| `chicago_name_match` | BOOLEAN |

## Website data: `data/chicago.json`

Built separately by `scripts/build_data.py` from Zillow home value files. The monthly pull does not change it.

| Field | Contents |
|---|---|
| `months` | Month labels, `YYYY-MM` |
| `series[]` | `name`, `values` (one per month): all homes, single-family, condo / co-op |
| `neighborhoods[]`, `zips[]` | `name`, `now`, `y1`, `y5`, `y10` (value now and 1, 5 and 10 years earlier) |
