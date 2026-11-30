# Research sprint R1: How complete is OpenStreetMap in Minnesota?

Nov 25, 2026 · for the Minnesota Car Free Living plan (backlog item: "measure OSM sidewalk completeness"; WP0.3)

**Tags used below:** **[Verified]** = I queried the data or read the source today. **[Inferred]** = my reasoning or prior knowledge, not checked against a primary source. **[To check]** = a named next step.

## Bottom line

1. **Minneapolis and St. Paul are well mapped for sidewalks and crossings, and getting better fast.** In both cities about 85 to 90% of street length carries a sidewalk tag, separately drawn sidewalks are about 1.1 to 1.3 km per km of street, and curb (kerb) points exist at 70 to 86% of crossings. Minneapolis sidewalk length in OSM grew from about 0.25 thousand km (2020) to about 2.8 thousand km (mid 2026). **[Verified, ohsome query]**
2. **Suburbs and regional cities are patchy, and small towns are weak.** Bloomington, Maple Grove, Rochester, Duluth and St. Cloud have roughly a third of the sidewalk geometry of the core cities per km of street, and almost no curb data. Mankato, Willmar and Bemidji have very little. **[Verified]** Some of that gap is a tagging difference, not missing data: suburban side paths are often drawn as `highway=cycleway` or `path`, not `footway=sidewalk`. **[Inferred]**
3. **Amenities are usable for big chains and civic places, weak for pharmacies, clinics and small grocers.** Statewide OSM has about 290 pharmacies, while Minnesota has on the order of 1,000 community pharmacies; and only 19 `shop=grocery` features (most small grocers are probably missing or tagged as convenience). **[Verified OSM counts; Inferred benchmark]**
4. **Decision this supports:** use OSM as the base network everywhere, but (a) treat OSM sidewalks as authoritative only where the coverage check says so (core cities now), (b) fall back to "street centerline with sidewalk assumed by context" plus a published confidence layer elsewhere, and (c) build amenities from OSM + Overture + federal lists, not OSM alone. The plan's risk row ("OSM incomplete outside Minneapolis and St. Paul") is confirmed; severity for amenities is higher than for sidewalks in the metro core.

## 1. Live coverage check (run today, no installs)

**How:** My cloud machine is blocked from OSM servers, so I ran read-only queries from Vincent's Chrome. The main Overpass server was at capacity, so I used the **ohsome API** (HeiGIT, OSM history, data snapshot dated 2026-07-01, latest available) for per-city numbers and **Geofabrik's Minnesota taginfo** (data as of 2026-11-24) for statewide tag counts.

**Caveat:** areas are rectangular bounding boxes around each city, not city limits, so they include some neighboring land (the St. Paul box includes parts of inner suburbs, for example). Treat these as indicative ratios, not official per-city figures. A proper run on city boundaries is in section 5.

"Streets" = OSM ways tagged primary, secondary, tertiary, residential, unclassified or living_street.

| Area | Street km | Sidewalk km per street km (`footway=sidewalk`) | % street length with any sidewalk tag | Crossings per street km | % of crossings with curb points | Bldgs | Addr. points |
|---|---|---|---|---|---|---|---|
| Minneapolis | 2,107 | 1.32 | 90% | 10.7 | 70% | 179,082 | 72,750 |
| St. Paul | 1,787 | 1.06 | 84% | 7.3 | 86% | 121,373 | 43,363 |
| Bloomington | 867 | 0.48 | 20% | 2.9 | 8% | 37,173 | 4,586 |
| Maple Grove | 631 | 0.45 | 19% | 2.4 | 1% | 17,417 | 3,373 |
| Eden Prairie | 515 | 0.39 | 6% | 1.2 | 6% | 14,496 | 1,057 |
| Woodbury | 681 | 0.13 | 54% * | 2.3 | 0% | 11,381 | 5,799 |
| Rochester | 975 | 0.43 | 13% | 2.3 | 2% | 27,736 | 7,274 |
| Duluth | 683 | 0.51 | 8% | 3.7 | 13% | 22,535 | 8,325 |
| St. Cloud | 620 | 0.55 | 6% | 5.2 | 4% | 15,431 | 808 |
| Mankato | 443 | 0.19 | 4% | 1.2 | 0% | 995 | 618 |
| Willmar | 203 | 0.13 | 8% | 2.2 | 0% | 1,306 | 424 |
| Bemidji | 163 | 0.11 | 0% | 1.1 | 3% | 5,265 | 315 |

\* Woodbury has many streets tagged but few drawn sidewalks; likely `sidewalk=no` tags or side paths drawn as cycleways. **[Inferred, check]**

**How to read the sidewalk ratio:** a street with sidewalks on both sides, fully mapped, scores about 2.0. Minneapolis at 1.3 suggests most of its sidewalks are drawn (the city has sidewalks on nearly all streets, **[Inferred]**). Suburbs at 0.4 to 0.5 means sidewalks are drawn on main roads and a minority of residential streets.

**Growth of drawn sidewalks (km, `footway=sidewalk`, Jan of each year, 2026 = July):** **[Verified]**

| Area | 2016 | 2018 | 2020 | 2022 | 2024 | 2026 |
|---|---|---|---|---|---|---|
| Minneapolis | 142 | 170 | 249 | 868 | 1,489 | 2,756 |
| Bloomington | 14 | 55 | 101 | 148 | 186 | 409 |
| Rochester | 179 | 180 | 195 | 240 | 305 | 378 |
| Mankato | 0 | 55 | 56 | 59 | 73 | 81 |

Minneapolis roughly doubled every two years since 2020. Changesets from organized mapping accounts tagged `#osmus-tasks` (OSM US tasking projects) appear in search results for sidewalk and crossing edits, which may explain part of the surge. **[Inferred; to check which projects covered Minnesota]**

**Amenities per area (count of OSM features, nodes + areas):** **[Verified]**

| Area | Supermarkets | Pharmacies | Clinics / doctors | Schools | Parks | Bus stops / platforms |
|---|---|---|---|---|---|---|
| Minneapolis | 62 | 22 | 70 | 143 | 337 | 3,004 |
| St. Paul | 63 | 18 | 46 | 121 | 259 | 2,000 |
| Bloomington | 10 | 6 | 10 | 26 | 81 | 914 |
| Rochester | 18 | 10 | 14 | 56 | 141 | 232 |
| Duluth | 11 | 8 | 12 | 24 | 83 | 1,054 |
| St. Cloud | 12 | 8 | 12 | 16 | 63 | 644 |
| Mankato | 5 | 7 | 8 | 15 | 44 | 22 |
| Willmar | 4 | 3 | 6 | 7 | 26 | 0 |
| Bemidji | 7 | 3 | 4 | 6 | 15 | 0 |

Note: Minneapolis with only 22 pharmacies in OSM looks low for a city of about 425,000 (I'd expect 60 to 100). **[Inferred, to check against the Board of Pharmacy list]** Small-city bus stops are essentially unmapped in OSM; use GTFS instead (it is the right source anyway).

**Statewide counts (Geofabrik taginfo, Minnesota, data to 2026-11-24):** **[Verified]**

- Sidewalks: 87,717 `footway=sidewalk` ways; 53,971 `footway=crossing` ways; 103,133 `highway=crossing` nodes (20,955 marked, 46,065 unmarked, 13,363 signalized).
- Curbs: 33,515 `barrier=kerb`; `kerb=lowered` 15,044, `flush` 1,120, `raised` 546; `tactile_paving=yes` 28,009. Ramps are the thinnest layer, and almost all in the two core cities.
- Sidewalk tags on streets: `sidewalk:both=*` 12,517, `sidewalk=*` 9,601, `sidewalk:left/right` about 8,700 each. Versus about 168,000 residential street ways statewide.
- Amenities: `shop=supermarket` 748, `shop=convenience` 1,447, `shop=grocery` 19, `amenity=pharmacy` 292, `amenity=clinic` 443, `amenity=doctors` 127, `amenity=school` 1,555, `leisure=park` 6,124, `amenity=library` 462, `highway=bus_stop` 15,161.
- Context: 342,152 objects with house numbers (Minnesota has roughly 2.5 million address points, so OSM addresses cover perhaps 15%; **[Inferred]**); `opening_hours` on only 11,163 objects, so "open when you need it" cannot rely on OSM.

## 2. What published studies say

- **Omar et al., 2022, "Crowdsourcing and Sidewalk Data" (UIC/NYU, [arXiv 2210.02350](https://arxiv.org/abs/2210.02350)).** Looked at OSM sidewalk tagging in 54 US cities. Only 11% of cities had sidewalk info on more than 10% of roads; 80% were under 5%. No Minnesota city named. Attributes like width, surface smoothness and curb type were nearly absent. No ground-truth comparison. **[Verified]** Takeaway: Minneapolis today (about 90% of street length tagged) is far above the 2022 US norm.
- **Nichols, Groth & Quinn, 2026, "Assessing the Accuracy and Completeness of OpenStreetMap Sidewalks" ([Prev Chronic Dis 23:260255](https://www.cdc.gov/pcd/issues/2026/26_0255.htm)).** Maryland, 141 tracts, 7,050 points checked against Google Street View. When OSM shows a sidewalk, it is almost always right (positive predictive value 99%), but OSM caught only 30% of real sidewalks: 20% in low-density tracts, 35% in high-density tracts. Agreement was lower in tracts with more minority residents. Authors advise caution for public-health use. **[Verified]** Takeaway: in OSM, a missing sidewalk usually means "not mapped", not "not there". That is why the plan should not penalize addresses for missing OSM sidewalks where coverage is low.
- **Metro Transit TOD Office, 2019, [Sidewalk Network Data Pilot](https://www.metrotransit.org/Data/Sites/1/media/tod/sidewalknetworkdatapilot_final_tod_2019.12.16.pdf).** Hand-digitized sidewalks around 3 sites (downtown St. Paul, south Minneapolis, Robbinsdale) in about 145 staff hours. Found that most metro cities had no usable sidewalk GIS, and recommended a single regional vendor dataset. Did not evaluate OSM, and published no dataset or license. **[Verified]** Takeaway: as of 2019 there was no regional sidewalk layer; I found no sign one exists now (**[To check]** on gis.data.mn.gov, which the old Geospatial Commons links now redirect to).
- **OSM wiki for Minnesota.** Listed imports are buildings only (Minneapolis 2021 plan with 174,406 footprints; Dakota County proposal; Coon Rapids; Golden Valley). No sidewalk or address import is listed. **[Verified]** The table above matches this: building counts jump where imports happened (Bemidji 5,265 vs. Mankato 995).
- **Skyway.run (2025 OSM diary, hankbp).** A volunteer is mapping the downtown Minneapolis skyway (about 80 linked blocks) in OSM and running a local "Mappy Hour" community. **[Verified]** Relevant to the plan's skyway backlog item and a possible collaborator.

## 3. Strong vs. weak, by place and layer

| Layer | Minneapolis & St. Paul | Inner and outer suburbs | Regional cities (Rochester, Duluth, St. Cloud) | Small towns and rural |
|---|---|---|---|---|
| Street network | Strong | Strong | Strong | Good (TIGER-derived; rural surface tags under active cleanup per OSM wiki) **[Inferred]** |
| Sidewalk geometry | Strong, still growing | Partial (main roads) | Partial | Weak to none |
| Crossings | Strong | Partial | Partial | Weak |
| Curb ramps | Good, the best in the state | Almost none | Almost none | None |
| Supermarkets, schools, parks | Good | Fair | Fair | Fair for parks and schools, sparse for stores **[Inferred]** |
| Pharmacies, clinics, small grocers | Weak | Weak | Weak | Weak |
| Transit stops | Good, but use GTFS | Fair | Fair (Duluth good) | None, use GTFS |
| Opening hours | Sparse everywhere | | | |

## 4. Fallback and cross-check sources

Licenses marked **[Verified]** were read today; the rest need a check before use (all go to the plan's license-review sprint).

| Need | Source | License / terms | Status |
|---|---|---|---|
| Sidewalks, city level | Minneapolis Public Works planimetrics (an ArcGIS `PW_Planimetric_Points` service is public; a sidewalk edge layer is expected) | Minneapolis open data policy; exact license **[To check]** | Found, not opened |
| Sidewalks, city level | Bloomington MN `Sidewalk_Edges` map service | Service requires a login token, so not public as is | **[Verified]** not open |
| Sidewalks, county level | Scott County "Sidewalks Planimetric Data" (vendor-digitized from 3-inch imagery) | **[To check]** (catalog page blocked automated reading) | Exists |
| Sidewalks, other | St. Paul, Hennepin, Dakota, Carver, Rochester, Duluth layers | **[To check]**; MnDOT and county ADA transition plans describe inventories, but I found no public download | Unknown |
| Sidewalk gaps, when no layer exists | Infer from context: sidewalk presence correlates with street class, era of development and density; or use Project Sidewalk style crowd audits | n/a | Method, **[Inferred]** |
| Grocery | USDA SNAP Retailer Locator (federal) | US federal data, generally public domain **[To check]** | Known |
| Grocery, pharmacy, clinic, everything | Overture Maps places | CDLA-Permissive-2.0 / Apache 2.0, no OSM data inside | **[Verified in plan]** |
| Pharmacies, clinics | CMS NPPES (NPI) registry; Minnesota Board of Pharmacy license list; HRSA health center sites | Federal: public domain; Board list: public record, format **[To check]** | Known |
| Schools | NCES EDGE public and private school locations; MDE school directory | Federal: public domain; MDE: **[To check]** | Known |
| Parks | Met Council regional parks, MN DNR, city park layers on gis.data.mn.gov | Mostly no use restrictions **[To check]** | Known |
| Transit stops | Metro Transit and other Minnesota GTFS feeds | Publisher terms per feed **[To check]** | Known |
| Addresses | MetroGIS regional address points; MnGeo statewide address points | Free open data with attribution **[Inferred, to check]** | Known |

## 5. What a Claude Code step on Vincent's computer should run (WP0.3 analysis)

Today's check used rectangles and public APIs. The repeatable version belongs in the repo once Claude Code is set up (WP0.6):

1. Download the Geofabrik Minnesota extract (`minnesota-latest.osm.pbf`, about 150 to 250 MB **[Inferred]**) and Census city boundaries (TIGER places, public domain).
2. With `pyrosm` or `osmium` + `geopandas`, compute for every Minnesota city and township, on true boundaries: street km, `footway=sidewalk` km per street km, % street length with sidewalk tags (counting `separate`, `no`, `both`, and side paths drawn as `cycleway`/`path` within about 15 m of a street), crossings per km, curb points per crossing, and amenity counts per 10,000 residents.
3. Ground-truth sidewalks in Minneapolis (and Scott County, if the license allows) by buffering the city sidewalk layer and measuring how much of it OSM matches (recall) and how much OSM sidewalk falls outside it (precision).
4. Ground-truth amenities: compare OSM and Overture against the SNAP list (grocery), Board of Pharmacy or NPPES (pharmacy), and NCES (schools) for the metro and three regional cities. Report recall per source.
5. Output a per-city **coverage grade** (A to D) that feeds the plan's confidence layer and the "data coverage report" in each state run.

Estimated effort: 1 to 2 sessions of 8 to 10 hours. No paid tools needed.

## 6. Suggested plan edits

- Data register, OSM row: change "Prior knowledge" to "Verified 2026-11-25; strong sidewalks in Minneapolis and St. Paul, weak elsewhere; see R1 memo".
- Risk register: keep "OSM incomplete outside core cities" at High; add "pharmacy and clinic coverage weak statewide (about 30%)".
- Method: add the rule "missing OSM sidewalk = unknown, not absent, unless the area's coverage grade is A".
- Backlog: mark "measure OSM sidewalk completeness" as partly done; add "confirm city sidewalk layer licenses (Minneapolis, St. Paul, Scott County)" and "contact local OSM mappers (Skyway.run, OSM US Pedestrian Working Group)".

## Sources (opened 2026-11-25)

- ohsome API, HeiGIT: https://api.ohsome.org/v1/ (queries run from Vincent's browser)
- Geofabrik taginfo, Minnesota: https://taginfo.geofabrik.de/north-america:us:minnesota/
- Omar et al. 2022: https://arxiv.org/abs/2210.02350
- Nichols, Groth, Quinn 2026: https://www.cdc.gov/pcd/issues/2026/26_0255.htm
- Metro Transit Sidewalk Network Data Pilot 2019: https://www.metrotransit.org/Data/Sites/1/media/tod/sidewalknetworkdatapilot_final_tod_2019.12.16.pdf
- OSM wiki, Minnesota and Minnesota imports: https://wiki.openstreetmap.org/wiki/Minnesota , https://wiki.openstreetmap.org/wiki/Category:Import_from_Minnesota
- Skyway.run diary: https://www.openstreetmap.org/user/hankbp/diary/407527
- MDH pharmacy closures (136 fewer community pharmacies in 2024 than 2009): https://www.health.state.mn.us/diseases/chronic/data/pharmacy.html
- Scott County sidewalks catalog record: https://geo.btaa.org/catalog/7c6f3b3e8fbe43db90306908a811ead6_0
- Bloomington MN sidewalk edges service: https://gis.bloomingtonmn.gov/arcgis/rest/services/Engineering/Sidewalk_Edges/MapServer
- OSM US Pedestrian Working Group: https://wiki.openstreetmap.org/wiki/PWG

OSM data © OpenStreetMap contributors, ODbL.
