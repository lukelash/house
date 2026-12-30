# Data schema

The database is `house.duckdb`, kept on the owner's computer in `../house-data`, outside this repository. It is rebuilt in full each month.

`pin` is the 14-digit parcel number stored as text; `pin10` is its first 10 digits. County source columns are stored as text except `pin` and `year`, so cast before doing arithmetic.

Readable names are ours. County and Assessor descriptions are the county portal's own. `matched_sales`, `zillow` and `redfin` descriptions are ours; for `redfin` they are our reading of its column headers, not Redfin's definitions. Regenerate the tables with `scripts/describe_schema.py`.

## `matched_sales`

- **Source:** Built by `scripts/monthly_pull.py`
- **One row is:** one parcel in a sale
- **Notes:** Start here. `is_market_sale` marks ordinary sales. Characteristics, address and assessed value come from the year closest to the sale year (`characteristics_year`, `assessed_year`).

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | 14-digit county parcel number. |
| `row_id` | Row ID | VARCHAR | County identifier for the sale row. |
| `doc_no` | Document number | VARCHAR | Number of the recorded sale document. |
| `sale_date` | Sale date | DATE | Date the sale was recorded. |
| `sale_price` | Sale price | DOUBLE | Price in dollars. One sale of several parcels may repeat the total on each. |
| `class` | Property class | VARCHAR | Assessor class code. |
| `property_type` | Property type | VARCHAR | condo (class 299), house (main single-family classes) or other. |
| `is_market_sale` | Ordinary market sale | BOOLEAN | At least $10,000 and not flagged by the county as multi-parcel, a non-market deed type, under $10,000 or a repeat within a year. |
| `address` | Street address | VARCHAR | Property address. |
| `zip` | ZIP code | VARCHAR | Property ZIP code, sometimes with the 4-digit extension. |
| `year_built` | Year built | DOUBLE | From house or condo characteristics. |
| `living_sf` | Interior square footage | DOUBLE | Building square feet for houses, unit square feet for condos. Lot size is not included. |
| `land_sf` | Lot square footage | DOUBLE | Houses only. |
| `bedrooms` | Bedrooms | DOUBLE | Number of bedrooms. |
| `full_baths` | Full bathrooms | DOUBLE | Number of full bathrooms. |
| `half_baths` | Half bathrooms | DOUBLE | Number of half bathrooms. |
| `cards` | Cards | BIGINT | Number of building records for a house parcel. |
| `is_parking_space` | Parking space | BOOLEAN | True when the condo unit is a parking space. |
| `characteristics_year` | Characteristics year | INTEGER | Tax year the characteristics were taken from. |
| `board_assessed` | Board of Review assessed total | DOUBLE | Assessed value after Board of Review appeals. Assessed value is not market value. |
| `certified_assessed` | Certified assessed total | DOUBLE | Assessed value certified by the Assessor. Assessed value is not market value. |
| `assessed_year` | Assessment year | INTEGER | Tax year of the assessed values. |
| `lat` | Latitude | DOUBLE | Parcel latitude. |
| `lon` | Longitude | DOUBLE | Parcel longitude. |
| `tax_code` | Tax code | VARCHAR | Identifies the set of taxing districts. |
| `community_area` | Community area | VARCHAR | Chicago community area name. |
| `ward` | Ward | VARCHAR | Chicago ward number. |
| `fema_flood_area` | FEMA flood hazard area | VARCHAR | Whether the parcel is in a FEMA special flood hazard area. |

## `sales`

- **Source:** Cook County Assessor, Parcel Sales (`wvhk-k5uv`)
- **One row is:** one parcel in a sale
- **Notes:** Join on `pin`, `year`. Includes buyer and seller names. Recent months are incomplete because sales arrive late.

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | Parcel Identification Number (PIN) |
| `year` | Tax year | INTEGER | Year |
| `township_code` | Township code | VARCHAR | Township code |
| `nbhd` | Assessor neighborhood | VARCHAR | Assessor neighborhood code, first two digits are township, last three are neighborhood |
| `class` | Class | VARCHAR | Property class |
| `sale_date` | Sale date | VARCHAR | Sale date (recorded, not executed) |
| `is_mydec_date` | Date from state declaration | VARCHAR | Indicates whether the sale date has been overwritten with a more precise value from IDOR (Illinois Department of Revenue). In the past the Assessor's ingest process truncated sale dates to the first of the month. Not all sales can be updated with dates from IDOR. |
| `sale_price` | Sale price | VARCHAR | Sale price |
| `doc_no` | Document number | VARCHAR | Sale document number. Corresponds to Clerk's document number |
| `deed_type` | Deed type | VARCHAR | Sale deed type |
| `mydec_deed_type` | State declaration deed type | VARCHAR | Deed type from MyDec, more granular than CCAO deed type. |
| `seller_name` | Seller name | VARCHAR | Sale seller name |
| `is_multisale` | Is multi-parcel sale | VARCHAR | Indicates whether a parcel was sold individually or as part of a larger group of PINs |
| `num_parcels_sale` | Parcels in sale | VARCHAR | The number of parcels that were part of the sale |
| `buyer_name` | Buyer name | VARCHAR | Sale buyer name |
| `sale_type` | Sale type | VARCHAR | Sale type |
| `sale_filter_same_sale_within_365` | Sale filter same sale within 365 | VARCHAR | Remove sale with the same value (for the same PIN) within 365 days |
| `sale_filter_less_than_10k` | Sale filter less than 10k | VARCHAR | Indicator for whether sale is less than $10K FMW |
| `sale_filter_deed_type` | Sale filter deed type | VARCHAR | Indicator for quit claim, executor, beneficiary and missing deed types |
| `row_id` | Row ID | VARCHAR | Unique row key for API |

## `houses`

- **Source:** Assessor, Single and Multi-Family Improvement Characteristics (`x54s-btds`)
- **One row is:** one building card per parcel per year
- **Notes:** Join on `pin`, `year`. A parcel can have several cards.

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | Parcel Identification Number (PIN) |
| `year` | Tax year | INTEGER | Tax year |
| `card` | Card (building) number | VARCHAR | Card number. Each card is an improvement/building on the parcel |
| `class` | Class | VARCHAR | Property class |
| `township_code` | Township code | VARCHAR | Township code |
| `tieback_key_pin` | Proration key parcel | VARCHAR | Tieback key PIN. Prorated properties (whose value is split across multiple PINs) have a "main" or key PIN |
| `tieback_proration_rate` | Tieback proration rate | VARCHAR | Tieback proration rate. Prorated properties (whose value is split across multiple PINs) pay taxes on the proportion of value on their PIN. In other words, assessed value is multiplied by proration rate to determine taxable assessed value |
| `card_proration_rate` | Card proration rate | VARCHAR | Card proration rate. Prorated parcels (whose value is split across multiple cards) pay taxes on the proportion of value on their card. In other words, assessed value is multiplied by proration rate to determine taxable assessed value. Cards are divisions within parcels, such as one of multiple buildings on a single parcel. |
| `cdu` | Condition, desirability and utility | VARCHAR | Condition, Desirability, and Utility code. Not well maintained. |
| `pin_is_multicard` | Multiple buildings on parcel | VARCHAR | Multicard PIN. Indicates whether the parcel contains more than one building (ADU, coach house, etc.) |
| `pin_num_cards` | Parcel number cards | VARCHAR | Number of cards on this parcel. Each card is an improvement/building |
| `pin_is_multiland` | Multiple land lines on parcel | VARCHAR | Multiland PIN. Indicates whether parcel has more than one landline |
| `pin_num_landlines` | Parcel number land lines | VARCHAR | Number of landlines on a parcel. The sum of all landline square footage should be equal to the total square footage of the parcel. Each landline can correspond to a different land price/rate |
| `char_yrblt` | Year built | VARCHAR | Year built |
| `char_bldg_sf` | Building square feet | VARCHAR | Building square feet. Square footage of the building, as measured from the exterior |
| `char_land_sf` | Land square feet | VARCHAR | Land square feet. Square footage of the land (not just the building) of the property. Note that a single PIN can have multiple landlines, meaning it can be associated with more than one land price/rate |
| `char_beds` | Bedrooms | VARCHAR | Number of bedrooms |
| `char_rooms` | Rooms | VARCHAR | Rooms. Number of total rooms in the building (excluding baths). Not to be confused with bedrooms |
| `char_fbath` | Full bathrooms | VARCHAR | Full baths. Defined as having a bath or shower. If this value is missing, the default value is set to 1 |
| `char_hbath` | Half bathrooms | VARCHAR | Half baths. Defined as bathrooms without a shower or bathtub |
| `char_frpl` | Fireplaces | VARCHAR | Fireplaces. Counted as the number of flues one can see from the outside of the building |
| `char_type_resd` | Residence type | VARCHAR | Type of residence |
| `char_cnst_qlty` | Construction quality | VARCHAR | Construction quality |
| `char_apts` | Apartments | VARCHAR | Apartments. Number of apartments for class 211 and 212 properties |
| `char_attic_fnsh` | Attic finish | VARCHAR | Attic finish |
| `char_gar1_att` | Garage attached | VARCHAR | Garage 1 attached |
| `char_gar1_area` | Garage included in building area | VARCHAR | Is Garage 1 physically included within the building area? If yes, the garage area is subtracted from the building square feet calculation by the field agent |
| `char_gar1_size` | Garage size | VARCHAR | Garage 1 size |
| `char_gar1_cnst` | Garage construction | VARCHAR | Garage 1 exterior wall material |
| `char_attic_type` | Attic type | VARCHAR | Attic type |
| `char_bsmt` | Basement | VARCHAR | Basement type |
| `char_ext_wall` | Exterior wall | VARCHAR | Exterior wall material |
| `char_heat` | Heat | VARCHAR | Central heating |
| `char_repair_cnd` | Repair condition | VARCHAR | Repair condition |
| `char_bsmt_fin` | Basement finish | VARCHAR | Basement finish |
| `char_roof_cnst` | Roof construction | VARCHAR | Roof material |
| `char_use` | Use | VARCHAR | Single vs. multi-family use |
| `char_site` | Site | VARCHAR | Site desirability |
| `char_ncu` | Commercial units | VARCHAR | Number of commercial units on the parcel (the vast majority are for properties with class 212) |
| `char_renovation` | Renovation | VARCHAR | Renovation |
| `char_porch` | Porch | VARCHAR | Porch |
| `char_air` | Air | VARCHAR | Central air conditioning |
| `char_tp_plan` | Design plan | VARCHAR | Design plan |
| `row_id` | Row ID | VARCHAR | Unique row key for API |

## `condos`

- **Source:** Assessor, Residential Condominium Unit Characteristics (`3r7i-mrz4`)
- **One row is:** one unit per year
- **Notes:** Join on `pin`, `year`. Unit size and bedrooms are often blank.

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | Parcel Identification Number (PIN). The last 4 digits identify the unit within the building |
| `pin10` | Parcel number (first 10 digits) | VARCHAR | Parcel Identification Number (10-digit). Identifies the condominium building |
| `card` | Card (building) number | VARCHAR | Card number. Generally not applicable to condominiums |
| `year` | Tax year | INTEGER | Tax year |
| `class` | Class | VARCHAR | Property class |
| `township_code` | Township code | VARCHAR | Township code |
| `tieback_key_pin` | Proration key parcel | VARCHAR | Tieback key PIN. Prorated properties (whose value is split across multiple PINs) have a "main" or key PIN |
| `tieback_proration_rate` | Tieback proration rate | VARCHAR | Tieback proration rate. Prorated properties (whose value is split across multiple PINs) pay taxes on the proportion of value on their PIN. In other words, assessed value is multiplied by proration rate to determine taxable assessed value |
| `card_proration_rate` | Card proration rate | VARCHAR | Card proration rate. Prorated parcels (whose value is split across multiple cards) pay taxes on the proportion of value on their card. In other words, assessed value is multiplied by proration rate to determine taxable assessed value. Cards are divisions within parcels, such as one of multiple buildings on a single parcel. |
| `char_yrblt` | Year built | VARCHAR | Year built |
| `char_building_sf` | Building square feet | VARCHAR | Condominium building total square feet. Sourced from listings and other sources |
| `char_unit_sf` | Unit square feet | VARCHAR | Condominium unit square feet. Sourced from listings and other sources |
| `char_bedrooms` | Bedrooms | VARCHAR | Condominium unit bedrooms. Sourced from listings and other sources |
| `char_full_baths` | Full baths | VARCHAR | Full baths. Defined as having a bath or shower. If this value is missing, the default value is set to 1 |
| `char_half_baths` | Half baths | VARCHAR | Half baths. Defined as bathrooms without a shower or bathtub |
| `char_building_non_units` | Building non units | VARCHAR | Total condominium building non-livable parcel count. Includes parking, storage areas, and common areas |
| `char_building_pins` | Building pins | VARCHAR | Total condominium building parcel count. Includes both livable and non-livable parcels |
| `char_land_sf` | Land square feet | VARCHAR | Land square feet. Same for all units in a building |
| `cdu` | Condition, desirability and utility | VARCHAR | Condition, Desirability, and Utility code. Not well maintained. |
| `pin_is_multiland` | Multiple land lines on parcel | VARCHAR | Multiland PIN indicator. Generally not applicable to condominiums |
| `pin_num_landlines` | Parcel number land lines | VARCHAR | Number of landlines on PIN. Generally not applicable to condominiums |
| `bldg_is_mixed_use` | Building is mixed use | VARCHAR | Condominium building contains non-residential units |
| `is_parking_space` | Is parking space | VARCHAR | Parking/garage space or storage unit indicator |
| `is_common_area` | Is common area | VARCHAR | Building common area indicator |
| `row_id` | Row ID | VARCHAR | Unique row key for API |

## `addresses`

- **Source:** Assessor, Parcel Addresses (`3723-97qp`)
- **One row is:** one parcel per year
- **Notes:** Join on `pin`, `year`. Owner and mailing names are not downloaded. Filtered to city name Chicago.

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | Parcel Identification Number (PIN) |
| `pin10` | Parcel number (first 10 digits) | VARCHAR | Parcel Identification Number (10-digit) |
| `year` | Tax year | INTEGER | Tax year |
| `prop_address_full` | Property address full | VARCHAR | Property street address |
| `prop_address_city_name` | Property address city name | VARCHAR | Property city |
| `prop_address_state` | Property address state | VARCHAR | Property state |
| `prop_address_zipcode_1` | Property address ZIP code | VARCHAR | Property zip code |

## `assessed_values`

- **Source:** Assessor, Assessed Values (`uzyt-m557`)
- **One row is:** one parcel per year
- **Notes:** Join on `pin`, `year`. `mailed_`, `certified_` and `board_` are successive stages.

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | Parcel Identification Number (PIN) |
| `year` | Tax year | INTEGER | Tax year |
| `class` | Class | VARCHAR | Property class |
| `township_code` | Township code | VARCHAR | Township code |
| `township_name` | Township name | VARCHAR | Township name |
| `nbhd` | Assessor neighborhood | VARCHAR | Assessor neighborhood code, first two digits are township, last three are neighborhood |
| `mailed_bldg` | Mailed building | VARCHAR | Assessor mailed building value |
| `mailed_land` | Mailed land | VARCHAR | Assessor mailed land value |
| `mailed_tot` | Mailed total | VARCHAR | Assessor mailed total value |
| `mailed_hie` | Mailed home improvement exemption | VARCHAR | Assessor mailed home improvement exemption value |
| `certified_bldg` | Certified building | VARCHAR | Assessor certified building value |
| `certified_land` | Certified land | VARCHAR | Assessor certified land value |
| `certified_tot` | Certified total | VARCHAR | Assessor certified total value |
| `certified_hie` | Certified home improvement exemption | VARCHAR | Assessor certified home improvement exemption value |
| `board_bldg` | Board building | VARCHAR | Board of Review certified building value |
| `board_land` | Board land | VARCHAR | Board of Review certified land value |
| `board_tot` | Board total | VARCHAR | Board of Review certified total value |
| `board_hie` | Board home improvement exemption | VARCHAR | Board of Review certified home improvement exemption value |
| `row_id` | Row ID | VARCHAR | Unique row key for API |

## `parcel_universe`

- **Source:** Assessor, Parcel Universe, current (`pabr-t5kh`)
- **One row is:** one parcel
- **Notes:** Join on `pin`. Retired parcels are absent, so some older sales have no location.

| Column | Name | Type | Description |
|---|---|---|---|
| `pin` | Parcel number | VARCHAR | Parcel Identification Number (PIN) |
| `pin10` | Parcel number (first 10 digits) | VARCHAR | Parcel Identification Number (10-digit) |
| `year` | Tax year | INTEGER | Tax year |
| `class` | Class | VARCHAR | Property class |
| `triad_name` | Triad name | VARCHAR | Triad name. Reassessment of property in Cook County is done within a triennial cycle, meaning it occurs every three years. The Cook County Assessor's Office alternates reassessments between triads: the north and west suburbs, the south and west suburbs and the City of Chicago. |
| `triad_code` | Triad code | VARCHAR | Triad code. Reassessment of property in Cook County is done within a triennial cycle, meaning it occurs every three years. The Cook County Assessor's Office alternates reassessments between triads: the north and west suburbs, the south and west suburbs and the City of Chicago. |
| `township_name` | Township name | VARCHAR | Township name |
| `township_code` | Township code | VARCHAR | Township code |
| `nbhd_code` | Neighborhood code | VARCHAR | Assessor neighborhood code, first two digits are township, last three are neighborhood |
| `tax_code` | Tax code | VARCHAR | Tax district code, as seen on individual property tax bills (Not currently up-to-date) |
| `zip_code` | ZIP code | VARCHAR | Property zip code |
| `lon` | Longitude | VARCHAR | Parcel centroid longitude |
| `lat` | Latitude | VARCHAR | Parcel centroid latitude |
| `x_3435` | State plane X | VARCHAR | Parcel centroid X coordinate (CRS 3435) |
| `y_3435` | State plane Y | VARCHAR | Parcel centroid Y coordinate (CRS 3435) |
| `census_block_group_geoid` | Census block group ID | VARCHAR | Census block group GEOID |
| `census_block_geoid` | Census block ID | VARCHAR | Census block GEOID |
| `census_congressional_district_geoid` | Census congressional district ID | VARCHAR | Census congressional district GEOID |
| `census_congressional_district_num` | Census congressional district number | VARCHAR | Census congressional district number |
| `census_county_subdivision_geoid` | Census county subdivision ID | VARCHAR | Census county subdivision GEOID |
| `census_place_geoid` | Census place ID | VARCHAR | Census place GEOID |
| `census_puma_geoid` | Census PUMA ID | VARCHAR | Census PUMA GEOID |
| `census_school_district_elementary_geoid` | Census school district elementary ID | VARCHAR | Census school district (elementary) GEOID |
| `census_school_district_secondary_geoid` | Census school district secondary ID | VARCHAR | Census school district (secondary) GEOID |
| `census_school_district_unified_geoid` | Census school district unified ID | VARCHAR | Census school district (unified) GEOID |
| `census_state_representative_geoid` | Census state representative ID | VARCHAR | Census state representative GEOID |
| `census_state_representative_num` | Census state representative number | VARCHAR | Census state representative number |
| `census_state_senate_geoid` | Census state senate ID | VARCHAR | Census state senate GEOID |
| `census_state_senate_num` | Census state senate number | VARCHAR | Census state senate number |
| `census_tract_geoid` | Census tract ID | VARCHAR | Census tract GEOID |
| `census_zcta_geoid` | Census ZIP area ID | VARCHAR | Census ZCTA GEOID |
| `census_data_year` | Census data year | VARCHAR | Census data year |
| `census_acs5_congressional_district_geoid` | Census ACS 5-year congressional district ID | VARCHAR | Census ACS5 congressional district GEOID |
| `census_acs5_congressional_district_num` | Census ACS 5-year congressional district number | VARCHAR | Census ACS5 congressional district number |
| `census_acs5_county_subdivision_geoid` | Census ACS 5-year county subdivision ID | VARCHAR | Census ACS5 county subdivision GEOID |
| `census_acs5_place_geoid` | Census ACS 5-year place ID | VARCHAR | Census ACS5 place GEOID |
| `census_acs5_puma_geoid` | Census ACS 5-year PUMA ID | VARCHAR | Census ACS5 PUMA GEOID |
| `census_acs5_school_district_elementary_geoid` | Census ACS 5-year school district elementary ID | VARCHAR | Census ACS5 school district (elementary) GEOID |
| `census_acs5_school_district_secondary_geoid` | Census ACS 5-year school district secondary ID | VARCHAR | Census ACS5 school district (secondary) GEOID |
| `census_acs5_school_district_unified_geoid` | Census ACS 5-year school district unified ID | VARCHAR | Census ACS5 school district (unified) GEOID |
| `census_acs5_state_representative_geoid` | Census ACS 5-year state representative ID | VARCHAR | Census ACS5 state representative GEOID |
| `census_acs5_state_representative_num` | Census ACS 5-year state representative number | VARCHAR | Census ACS5 state representative number |
| `census_acs5_state_senate_geoid` | Census ACS 5-year state senate ID | VARCHAR | Census ACS5 state senate GEOID |
| `census_acs5_state_senate_num` | Census ACS 5-year state senate number | VARCHAR | Census ACS5 state senate number |
| `census_acs5_tract_geoid` | Census ACS 5-year tract ID | VARCHAR | Census ACS5 tract GEOID |
| `census_acs5_data_year` | Census ACS 5-year data year | VARCHAR | Census ACS5 data year |
| `cook_board_of_review_district_num` | Cook County board of review district number | VARCHAR | Board of Review district number |
| `cook_board_of_review_district_data_year` | Cook County board of review district data year | VARCHAR | Board of Review district data year |
| `cook_commissioner_district_num` | Cook County commissioner district number | VARCHAR | Commissioner district number |
| `cook_commissioner_district_data_year` | Cook County commissioner district data year | VARCHAR | Commissioner district data year |
| `cook_judicial_district_num` | Cook County judicial district number | VARCHAR | Judicial district number |
| `cook_judicial_district_data_year` | Cook County judicial district data year | VARCHAR | Judicial district data year |
| `cook_municipality_num` | Cook County municipality number | VARCHAR | Municipality number per Cook County spatial records |
| `cook_municipality_name` | Cook County municipality name | VARCHAR | Municipality name per Cook County spatial records |
| `cook_municipality_data_year` | Cook County municipality data year | VARCHAR | Municipality data year per Cook County spatial records |
| `ward_num` | Ward number | VARCHAR | Ward number |
| `ward_chicago_data_year` | Ward chicago data year | VARCHAR | Chicago ward data year |
| `ward_evanston_data_year` | Ward evanston data year | VARCHAR | Evanston ward data year |
| `chicago_community_area_num` | Chicago community area number | VARCHAR | Chicago community area number |
| `chicago_community_area_name` | Chicago community area name | VARCHAR | Chicago community area name |
| `chicago_community_area_data_year` | Chicago community area data year | VARCHAR | Chicago community area data year |
| `chicago_industrial_corridor_num` | Chicago industrial corridor number | VARCHAR | Chicago industrial corridor number |
| `chicago_industrial_corridor_name` | Chicago industrial corridor name | VARCHAR | Chicago industrial corridor name |
| `chicago_industrial_corridor_data_year` | Chicago industrial corridor data year | VARCHAR | Chicago industrial corridor data year |
| `chicago_police_district_num` | Chicago police district number | VARCHAR | Chicago police district number |
| `chicago_police_district_data_year` | Chicago police district data year | VARCHAR | Chicago police district data year |
| `econ_coordinated_care_area_num` | Coordinated care area number | VARCHAR | Coordinated Care Area number |
| `econ_coordinated_care_area_data_year` | Coordinated care area data year | VARCHAR | Coordinated Care Area data year |
| `econ_enterprise_zone_num` | Enterprise zone number | VARCHAR | Enterprise Zone number |
| `econ_enterprise_zone_data_year` | Enterprise zone data year | VARCHAR | Enterprise Zone data year |
| `econ_industrial_growth_zone_num` | Industrial growth zone number | VARCHAR | Industrial Growth Zone number |
| `econ_industrial_growth_zone_data_year` | Industrial growth zone data year | VARCHAR | Industrial Growth Zone data year |
| `econ_qualified_opportunity_zone_num` | Qualified opportunity zone number | VARCHAR | Qualified Opportunity Zone number |
| `econ_qualified_opportunity_zone_data_year` | Qualified opportunity zone data year | VARCHAR | Qualified Opportunity Zone data year |
| `econ_central_business_district_num` | Central business district number | VARCHAR | Chicago central business district number |
| `econ_central_business_district_data_year` | Central business district data year | VARCHAR | Chicago central business district data year |
| `env_flood_fema_sfha` | In FEMA flood hazard area | VARCHAR | FEMA Special Flood Hazard Area (SFHA) indicator |
| `env_flood_fema_data_year` | Flood FEMA data year | VARCHAR | FEMA Special Flood Hazard Area (SFHA) data year |
| `env_flood_fs_factor` | Flood Factor score | VARCHAR | First Street Flood Factor |
| `env_flood_fs_risk_direction` | Flood risk direction | VARCHAR | First Street flood risk direction |
| `env_flood_fs_data_year` | Flood fs data year | VARCHAR | First Street data year |
| `env_ohare_noise_contour_no_buffer_bool` | O'Hare noise contour number buffer | VARCHAR | O'Hare noise contour indicator (no buffer). Indicates whether or not a parcel's centroid is within O'Hare's 65 DNL noise contour |
| `env_ohare_noise_contour_half_mile_buffer_bool` | O'Hare noise contour half mile buffer | VARCHAR | O'Hare noise contour indicator (1/2 mile buffer). Indicates whether or not a parcel's centroid is within O'Hare's 65 DNL noise contour, buffered by 1/2 mile |
| `env_ohare_noise_contour_data_year` | O'Hare noise contour data year | VARCHAR | O'Hare noise contour data year. The "omp" value corresponds to the projected noise contour upon completion of the O'Hare Modernization Project |
| `env_airport_noise_dnl` | Airport noise day-night level | VARCHAR | Airport continuous noise surface estimated DNL |
| `env_airport_noise_data_year` | Airport noise data year | VARCHAR | Airport continuous noise surface estimated data year |
| `school_elementary_district_geoid` | School elementary district ID | VARCHAR | School district (elementary) GEOID, derived from Cook County and City of Chicago shapefiles. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `school_elementary_district_name` | School elementary district name | VARCHAR | School district (elementary) name, derived from Cook County and City of Chicago shapefiles. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `school_secondary_district_geoid` | School secondary district ID | VARCHAR | School district (secondary) GEOID, derived from Cook County and City of Chicago shapefiles. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `school_secondary_district_name` | School secondary district name | VARCHAR | School district (secondary) name, derived from Cook County and City of Chicago shapefiles. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `school_unified_district_geoid` | School unified district ID | VARCHAR | School district (unified) GEOID, derived from Cook County and City of Chicago shapefiles. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `school_unified_district_name` | School unified district name | VARCHAR | School district (unified) name, derived from Cook County and City of Chicago shapefiles. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `school_school_year` | School school year | VARCHAR | School year |
| `school_data_year` | School data year | VARCHAR | School data year |
| `tax_municipality_num` | Tax municipality number | VARCHAR | Municipality number per Cook County tax records |
| `tax_municipality_name` | Tax municipality name | VARCHAR | Municipality name per Cook County tax records |
| `tax_school_elementary_district_num` | Tax school elementary district number | VARCHAR | School district (elementary) number, derived from tax district. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `tax_school_elementary_district_name` | Tax school elementary district name | VARCHAR | School district (elementary) name, derived from tax district. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `tax_school_secondary_district_num` | Tax school secondary district number | VARCHAR | School district (secondary) number, derived from tax district. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `tax_school_secondary_district_name` | Tax school secondary district name | VARCHAR | School district (secondary) name, derived from tax district. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `tax_school_unified_district_num` | Tax school unified district number | VARCHAR | School district (unified) number, derived from tax district. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `tax_school_unified_district_name` | Tax school unified district name | VARCHAR | School district (unified) name, derived from tax district. Chicago Public Schools are associated with attendance areas where suburban schools are associated with districts. |
| `tax_community_college_district_num` | Tax community college district number | VARCHAR | Community college district number |
| `tax_community_college_district_name` | Tax community college district name | VARCHAR | Community college district name |
| `tax_fire_protection_district_num` | Tax fire protection district number | VARCHAR | Fire protection district number |
| `tax_fire_protection_district_name` | Tax fire protection district name | VARCHAR | Fire protection district name |
| `tax_library_district_num` | Tax library district number | VARCHAR | Library district number |
| `tax_library_district_name` | Tax library district name | VARCHAR | Library district name |
| `tax_park_district_num` | Tax park district number | VARCHAR | Park district number |
| `tax_park_district_name` | Tax park district name | VARCHAR | Park district name |
| `tax_sanitation_district_num` | Tax sanitation district number | VARCHAR | Sanitation district number |
| `tax_sanitation_district_name` | Tax sanitation district name | VARCHAR | Sanitation district name |
| `tax_special_service_area_num` | Tax special service area number | VARCHAR | Special Service Area number |
| `tax_special_service_area_name` | Tax special service area name | VARCHAR | Special Service Area name |
| `tax_tif_district_num` | Tax TIF district number | VARCHAR | TIF district number |
| `tax_tif_district_name` | Tax TIF district name | VARCHAR | TIF district name |
| `tax_data_year` | Tax data year | VARCHAR | Data year for municipality, school, community college, fire, library, park, sanitary, special service area, and tax increment financing tax districts. |
| `access_cmap_walk_id` | Access CMAP walk ID | VARCHAR | CMAP walkability grid ID. From CMAP's ON TO 2050 spatial data files |
| `access_cmap_walk_nta_score` | Access CMAP walk no transit score | VARCHAR | CMAP walkability score (no transit). From CMAP's ON TO 2050 spatial data files |
| `access_cmap_walk_total_score` | Access CMAP walk total score | VARCHAR | CMAP walkability total score. From CMAP's ON TO 2050 spatial data files |
| `access_cmap_walk_data_year` | Access CMAP walk data year | VARCHAR | CMAP walkability data year |
| `misc_subdivision_id` | Subdivision ID | VARCHAR | Subdivision ID |
| `misc_subdivision_data_year` | Subdivision data year | VARCHAR | Subdivision data year |
| `row_id` | Row ID | VARCHAR | Unique row key for API |

## `zillow`

- **Source:** Zillow Research public CSVs, Chicago rows only
- **One row is:** one metric, area and month
- **Notes:** No parcel key. Match on ZIP (`area_level='zip'`, `region_name`) and month. `metro` rows cover the whole metro area.

| Column | Name | Type | Description |
|---|---|---|---|
| `metric` | Measure | VARCHAR | Which Zillow measure; see the metrics table below. |
| `area_level` | Area level | VARCHAR | metro, city, zip or neighborhood. |
| `region_id` | Region ID | VARCHAR | The source's identifier for the area. |
| `region_name` | Area name | VARCHAR | Metro, city, ZIP code or neighborhood name. |
| `month` | Month | DATE | Month the value describes (month end). |
| `value` | Value | DOUBLE | The measure's value, in the unit of that measure. |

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

| Column | Name | Type | Description |
|---|---|---|---|
| `last_updated` | Last updated | DATE | Date Redfin last updated the row. |
| `frequency` | Frequency | VARCHAR | Monthly or Rolling 3 Months. |
| `period_begin` | Period begin | DATE | First day of the period. |
| `period_end` | Period end | DATE | Last day of the period. |
| `region_id` | Region ID | VARCHAR | The source's identifier for the area. |
| `area_level` | Area level | VARCHAR | metro, city, zip or neighborhood. |
| `region_name` | Area name | VARCHAR | Metro, city, ZIP code or neighborhood name. |
| `seasonally_adjusted` | Seasonally adjusted | BOOLEAN | Whether seasonal effects were removed. |
| `homes_sold` | Homes sold | DOUBLE | Homes sold in the period. |
| `homes_sold_mom_pct` | Homes sold, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: homes sold in the period. |
| `homes_sold_yoy_pct` | Homes sold, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: homes sold in the period. |
| `median_sale_price_nsa_usd` | Median sale price (not seasonally adjusted) ($) | DOUBLE | Median sale price, not seasonally adjusted. |
| `median_sale_price_nsa_mom_pct` | Median sale price (not seasonally adjusted), change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: median sale price, not seasonally adjusted. |
| `median_sale_price_nsa_yoy_pct` | Median sale price (not seasonally adjusted), change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: median sale price, not seasonally adjusted. |
| `median_days_on_market_days` | Median days on market (days) | DOUBLE | Median days listings were on the market. |
| `median_days_on_market_mom_days` | Median days on market, change from a month earlier | DOUBLE | Change from a month earlier, in days. Measure: median days listings were on the market. |
| `median_days_on_market_yoy_days` | Median days on market, change from a year earlier | DOUBLE | Change from a year earlier, in days. Measure: median days listings were on the market. |
| `average_sale_to_list_ratio_pct` | Average sale to list ratio (%) | DOUBLE | Average sale price as a percent of list price. |
| `average_sale_to_list_ratio_mom_ppts` | Average sale to list ratio, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: average sale price as a percent of list price. |
| `average_sale_to_list_ratio_yoy_ppts` | Average sale to list ratio, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: average sale price as a percent of list price. |
| `share_sold_above_original_list_pct` | Share sold above original list (%) | DOUBLE | Share of sales above the original list price. |
| `share_sold_above_original_list_mom_ppts` | Share sold above original list, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of sales above the original list price. |
| `share_sold_above_original_list_yoy_ppts` | Share sold above original list, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of sales above the original list price. |
| `new_listings` | New listings | DOUBLE | Homes newly listed. |
| `new_listings_mom_pct` | New listings, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: homes newly listed. |
| `new_listings_yoy_pct` | New listings, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: homes newly listed. |
| `active_listings` | Active listings | DOUBLE | Listings active during the period. |
| `active_listings_mom_pct` | Active listings, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: listings active during the period. |
| `active_listings_yoy_pct` | Active listings, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: listings active during the period. |
| `inventory` | Inventory | DOUBLE | Homes for sale. |
| `inventory_mom_pct` | Inventory, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: homes for sale. |
| `inventory_yoy_pct` | Inventory, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: homes for sale. |
| `pending_sales` | Pending sales | DOUBLE | Homes that went under contract. |
| `pending_sales_mom_pct` | Pending sales, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: homes that went under contract. |
| `pending_sales_yoy_pct` | Pending sales, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: homes that went under contract. |
| `median_new_listing_price_usd` | Median new listing price ($) | DOUBLE | Median list price of new listings. |
| `median_new_listing_price_mom_pct` | Median new listing price, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: median list price of new listings. |
| `median_new_listing_price_yoy_pct` | Median new listing price, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: median list price of new listings. |
| `median_new_listing_price_per_sq_ft_usd` | Median new listing price per square foot ($) | DOUBLE | Median list price per square foot of new listings. |
| `median_new_listing_price_per_sq_ft_mom_pct` | Median new listing price per square foot, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: median list price per square foot of new listings. |
| `median_new_listing_price_per_sq_ft_yoy_pct` | Median new listing price per square foot, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: median list price per square foot of new listings. |
| `median_sale_price_per_sq_ft_usd` | Median sale price per square foot ($) | DOUBLE | Median sale price per square foot. |
| `median_sale_price_per_sq_ft_mom_pct` | Median sale price per square foot, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: median sale price per square foot. |
| `median_sale_price_per_sq_ft_yoy_pct` | Median sale price per square foot, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: median sale price per square foot. |
| `months_of_supply` | Months of supply | DOUBLE | Months needed to sell the inventory at the current sales pace. |
| `months_of_supply_mom_months` | Months of supply, change from a month earlier | DOUBLE | Change from a month earlier, in months. Measure: months needed to sell the inventory at the current sales pace. |
| `months_of_supply_yoy_months` | Months of supply, change from a year earlier | DOUBLE | Change from a year earlier, in months. Measure: months needed to sell the inventory at the current sales pace. |
| `percent_off_market_in_two_weeks_pct` | Percent off market in two weeks (%) | DOUBLE | Share of new listings under contract within two weeks. |
| `percent_off_market_in_two_weeks_mom_ppts` | Percent off market in two weeks, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of new listings under contract within two weeks. |
| `percent_off_market_in_two_weeks_yoy_ppts` | Percent off market in two weeks, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of new listings under contract within two weeks. |
| `average_sale_to_original_list_ratio_pct` | Average sale to original list ratio (%) | DOUBLE | Average sale price as a percent of the original list price. |
| `average_sale_to_original_list_ratio_mom_ppts` | Average sale to original list ratio, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: average sale price as a percent of the original list price. |
| `average_sale_to_original_list_ratio_yoy_ppts` | Average sale to original list ratio, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: average sale price as a percent of the original list price. |
| `share_sold_above_list_pct` | Share sold above list (%) | DOUBLE | Share of sales above list price. |
| `share_sold_above_list_mom_ppts` | Share sold above list, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of sales above list price. |
| `share_sold_above_list_yoy_ppts` | Share sold above list, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of sales above list price. |
| `share_sold_below_list_pct` | Share sold below list (%) | DOUBLE | Share of sales below list price. |
| `share_sold_below_list_mom_ppts` | Share sold below list, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of sales below list price. |
| `share_sold_below_list_yoy_ppts` | Share sold below list, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of sales below list price. |
| `share_sold_below_original_list_pct` | Share sold below original list (%) | DOUBLE | Share of sales below the original list price. |
| `share_sold_below_original_list_mom_ppts` | Share sold below original list, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of sales below the original list price. |
| `share_sold_below_original_list_yoy_ppts` | Share sold below original list, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of sales below the original list price. |
| `share_sold_at_list_pct` | Share sold at list (%) | DOUBLE | Share of sales at list price. |
| `share_sold_at_list_mom_ppts` | Share sold at list, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of sales at list price. |
| `share_sold_at_list_yoy_ppts` | Share sold at list, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of sales at list price. |
| `share_sold_at_original_list_pct` | Share sold at original list (%) | DOUBLE | Share of sales at the original list price. |
| `share_sold_at_original_list_mom_ppts` | Share sold at original list, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of sales at the original list price. |
| `share_sold_at_original_list_yoy_ppts` | Share sold at original list, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of sales at the original list price. |
| `age_of_inventory_days` | Age of inventory (days) | DOUBLE | Typical days current listings have been for sale. |
| `age_of_inventory_mom_days` | Age of inventory, change from a month earlier | DOUBLE | Change from a month earlier, in days. Measure: typical days current listings have been for sale. |
| `age_of_inventory_yoy_days` | Age of inventory, change from a year earlier | DOUBLE | Change from a year earlier, in days. Measure: typical days current listings have been for sale. |
| `inventory_over_60_days` | Inventory over 60 days | DOUBLE | Listings for sale more than 60 days. |
| `inventory_over_60_days_mom_pct` | Inventory over 60 days, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: listings for sale more than 60 days. |
| `inventory_over_60_days_yoy_pct` | Inventory over 60 days, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: listings for sale more than 60 days. |
| `percent_inventory_over_60_days_pct` | Percent inventory over 60 days (%) | DOUBLE | Share of inventory for sale more than 60 days. |
| `percent_inventory_over_60_days_mom_ppts` | Percent inventory over 60 days, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of inventory for sale more than 60 days. |
| `percent_inventory_over_60_days_yoy_ppts` | Percent inventory over 60 days, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of inventory for sale more than 60 days. |
| `off_market_in_one_week` | Off market in one week | DOUBLE | Listings under contract within one week. |
| `off_market_in_one_week_mom_pct` | Off market in one week, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: listings under contract within one week. |
| `off_market_in_one_week_yoy_pct` | Off market in one week, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: listings under contract within one week. |
| `percent_off_market_in_one_week_pct` | Percent off market in one week (%) | DOUBLE | Share of new listings under contract within one week. |
| `percent_off_market_in_one_week_mom_ppts` | Percent off market in one week, change from a month earlier | DOUBLE | Change from a month earlier, in percentage points. Measure: share of new listings under contract within one week. |
| `percent_off_market_in_one_week_yoy_ppts` | Percent off market in one week, change from a year earlier | DOUBLE | Change from a year earlier, in percentage points. Measure: share of new listings under contract within one week. |
| `off_market_in_two_weeks` | Off market in two weeks | DOUBLE | Listings under contract within two weeks. |
| `off_market_in_two_weeks_mom_pct` | Off market in two weeks, change from a month earlier | DOUBLE | Change from a month earlier, in percent. Measure: listings under contract within two weeks. |
| `off_market_in_two_weeks_yoy_pct` | Off market in two weeks, change from a year earlier | DOUBLE | Change from a year earlier, in percent. Measure: listings under contract within two weeks. |
| `metro` | Metro | VARCHAR | Metro area of the neighborhood or ZIP. |
| `chicago_name_match` | Chicago name match | BOOLEAN | Added by us: neighborhood name matches a Chicago neighborhood or community area. Approximate. |

## Website data: `data/chicago.json`

Built separately by `scripts/build_data.py` from Zillow home value files. The monthly pull does not change it.

| Field | Contents |
|---|---|
| `months` | Month labels, `YYYY-MM` |
| `series[]` | `name`, `values` (one per month): all homes, single-family, condo / co-op |
| `neighborhoods[]`, `zips[]` | `name`, `now`, `y1`, `y5`, `y10` (value now and 1, 5 and 10 years earlier) |
