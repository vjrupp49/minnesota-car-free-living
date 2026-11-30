# R3: Which Minnesota places publish sidewalk data we can use as ground truth

Nov 30, 2026 · for the Minnesota Car Free Living plan, WP0.3 follow-up (decision 5 in the Nov 29 update) · research only, no code changes

**Tags:** **[Verified]** = read from the publisher's live service or catalog record on Nov 30, 2026 (counts, fields, dates, license text). **[Inferred]** = reasoning or a reading of field names, not checked against documentation or the ground. Lengths were computed by me from each layer's geometry in UTM 15N; ArcGIS's own `Shape__Length` is in Web Mercator and overstates Minnesota lengths by about 40%, so don't reuse it.

## Bottom line

1. **St. Paul is the only other city with a Minneapolis-grade reference, and it is arguably better.** It publishes a public-domain sidewalk layer keyed to block face and street side (16,132 segments, about 1,908 km, with `STREETALL`, `F_XSTREET`, `T_XSTREET`, `SIDE` = ODD/EVEN), plus a separate **Sidewalk Gaps** layer of 6,276 "Not Built" segments (about 510 km). Together they say both where sidewalks are *and* where they are known to be missing, which is what the headline side-based measure needs. **[Verified]** Recommended as the second ground-truth city.
2. **Ramsey County publishes 2024 imagery-derived sidewalk polygons countywide** (146,357 `FeatureCode = SW` polygons). That covers St. Paul again plus Roseville, Maplewood, Shoreview and the other Ramsey suburbs, with a single method and vintage. Presence only, but because it is traced from complete aerial coverage, a missing polygon is a reasonable "no sidewalk". **[Verified counts; Inferred on absence]** Best candidate for suburban ground truth.
3. **Usable as presence-only references (recall checks, not the headline):** Rochester (draft), Duluth, St. Cloud area, Bloomington (polygons), Scott County (polygons), Brooklyn Park, St. Louis Park, Minnetonka, and MnDOT's statewide trunk-highway sidewalk inventory. **[Verified exists and public]**
4. **Nothing found for Hopkins, Hennepin County (city streets), Met Council, Anoka, or Washington County.** Hennepin only maps sidewalks along county roads (544 km). Met Council has no regional sidewalk layer, consistent with Metro Transit's 2019 pilot (R1). **[Verified absent from ArcGIS Online search; Inferred absent elsewhere]**
5. **Licenses:** only St. Paul says "Public Domain" outright. The rest carry "as is / no warranty / reference only" disclaimers without a stated license. That is fine for **internal validation** (we compare, we don't redistribute), but we should not republish their geometry until each is cleared. **[Verified text; Inferred on use]**

## How the search was done

- Queried the ArcGIS Online catalog (where nearly every Minnesota city and county publishes) for Feature/Map Services titled sidewalk, sidewalks, pedestrian, walkway, curb ramp, or trails-and-sidewalks with an extent inside Minnesota: about 180 hits after removing crash, snow, petition and plan layers. Then searched by name for each target agency. Ran from Vincent's Chrome because the cloud container can't reach these hosts. **[Verified]**
- For each candidate, read the item record (owner org, dates, license), the layer schema, the feature count, and computed true length. **[Verified]**
- The BTAA Geoportal blocked automated search with a browser check, and the old Minnesota Geospatial Commons is mid-migration, so neither was searched directly. Anything that exists only as a zip on the Commons may be missed. **[Verified limitation]**

## The table

"Ground truth?" uses three levels:
- **A, headline-grade:** per street side, with both presence and absence
- **B, recall-grade:** complete presence layer; absence can be inferred
- **C, partial:** presence only, incomplete or unclear scope

| Place / publisher | Dataset | Format, size | Coverage | Vintage | License | Ground truth? |
|---|---|---|---|---|---|---|
| **St. Paul** (city) | [Sidewalks](https://information.stpaul.gov/datasets/f043cdd6b45c44339c7f2a25be3a824b_6) ([service](https://services1.arcgis.com/9meaaHE3uiba0zr8/arcgis/rest/services/Sidewalks/FeatureServer/6)) | Polyline, 16,132 segments, ~1,908 km; fields incl. street, from/to cross street, `SIDE`, `OWNERSHIP`, `INSTALL_YR`, `Bridge` | Whole city | Item updated 2024-05-09 | **Public Domain** + as-is disclaimer that must travel with copies | **A** (with gaps layer) |
| St. Paul (city) | [Sidewalk Gaps](https://www.arcgis.com/home/item.html?id=56ae4e6cb95845978dd33fe5e5d6e2c8) | Polyline, 6,276 segments, all `Status = Not Built`, ~510 km | Whole city | 2023-05-04 | Not checked; same publisher, so probably Public Domain **[Inferred]** | Supplies the **absence** half |
| St. Paul (city) | [Deepwalk Sidewalk Condition](https://www.arcgis.com/home/item.html?id=88436755096844cb8aa42077e674cfe4) | 63,607 defect points with photo links | City | 2026-09-30 | Not stated | Not ground truth for presence; useful for a future condition indicator |
| **Ramsey County** | [Transportation Structures](https://data-ramseygis.opendata.arcgis.com/datasets/c00da14c6afc4459acb760ffe8ef402b_0) ([service](https://gis.ramseycountymn.gov/server/rest/services/Structure/STRUC_Transportation_ViewOnly/FeatureServer/0)); CSV, shapefile, GeoJSON downloads | Polygon; 146,357 sidewalk (`SW`), plus driveways, trails, roads, etc. | Whole county | Traced from **2024** aerials; `UpdateDate` 2026-03-06; catalog modified 2026-10-13 | "Use constraints: none", acknowledgment requested; full terms in metadata (not read) | **B** |
| **Rochester** (city) | [Sidewalk Inventory In Place](https://www.arcgis.com/home/item.html?id=8a602b00d14f4caba32472e74e0af9bc) | Polyline, 33,728 features, ~1,091 km, **no attributes** | City | 2026-09-17 | Accessibility statement only; no license | **C**: publisher says "draft data and not comprehensive or authoritative… information is known to be missing" |
| **Duluth** (city) | [Sidewalks and curb ramps](https://www.arcgis.com/home/item.html?id=fea63ac489da4411be974ff80bcf978e), layer 1 "Sidewalk Condition" | Polyline, 8,070 features, ~660 km; `STATUS` Good/Fair/Poor, `Owner` | City | Item updated 2026-10-19 | City disclaimer, no license | **B/C**: presence only, condition-graded **[Inferred complete; not checked]** |
| Duluth (ARDC) | [DuluthSidewalks13](https://www.arcgis.com/home/item.html?id=af625859553f4d0f9ebb9898bbd46d96) | Polyline, 6,563 features, ~671 km; width, condition | City | **Field inventory, summer 2013** | None stated | Older cross-check for the city layer |
| **St. Cloud area** | [Sidewalks](https://www.arcgis.com/home/item.html?id=62a8e7ffe1c34f5bb64f69add9daf759) | Polyline, 2,293 features, ~552 km; `Jurisdicti`, `Ownership`, `Year_Insta`, from/to points | St. Cloud (1,598), Sauk Rapids, Sartell, Waite Park, St. Joseph… | Updated 2026-09-01 | None stated | **B/C**: publisher org not named on the item (account `MHotak_NN`), probably the regional planning org **[Inferred]** |
| **Bloomington** (city) | [Sidewalk Area](https://gis.bloomingtonmn.gov/arcgis/rest/services/Engineering/Sidewalk_Area/MapServer/0) | Polygon, 2,209, ~869 km perimeter (about 430 km of walk) | City | 2025-08-22 | None stated | **B** if complete. The city's `Sidewalk_Edges` service needs a token (not open), as R1 found |
| Scott County | [Sidewalks Planimetric Data](https://www.arcgis.com/home/item.html?id=9a97b5bd3cd64413babf4c30ebfe2294) | Polygon, 38,807, ~3,175 km perimeter | Countywide (Shakopee, Prior Lake, Savage…) | Item 2024-12-11; `DATE_COLLECTED` empty | Disclaimer, no license | **B** **[Inferred: planimetric = imagery-traced]** |
| Brooklyn Park | [Sidewalks](https://www.arcgis.com/home/item.html?id=734f17c54cd04c75a7451eff036b5641) | Polyline, 1,506, ~196 km; width, install year, inspection year | City | 2025-07-10 | "General reference only" | **B**: city says 114 mi (183 km), close to my 196 km |
| St. Louis Park | [Sidewalks](https://www.arcgis.com/home/item.html?id=a241a9d1c1e3484ba111defa7ccc1ce1) | Polyline, 1,493, ~203 km | City | **2020-01-05** | None | C (stale) |
| Minnetonka | [MinnetonkaSidewalks](https://www.arcgis.com/home/item.html?id=2d47fd1472f94d2aba157c385ceea5b3) | Polyline, 729, ~141 km; ADA, condition, trail vs sidewalk | City | 2026-09-08 | None | B/C |
| **MnDOT** | [Pedestrian Access Route (sidewalk) inventory](https://www.arcgis.com/home/item.html?id=58234b0a58bd4b8facb8f19e2eaf7262), layer 0 | Polyline, 32,613, ~1,605 km; width, material, boulevard, build year | **Trunk highways only**, statewide (Minneapolis, St. Paul, Marshall, Bemidji, Rochester, Duluth, Thief River Falls, Grand Rapids…) | Collected 2018 onward; updated 2026-03-11; moving to MnDOT TAMS | MnDOT disclaimers and legal notices | **B for state highway corridors only.** Useful in small towns where the main street is a trunk highway |
| Hennepin County | [Bike and Pedestrian System](https://www.arcgis.com/home/item.html?id=938c8598f0a0439a8d612bb7894a05cc) | Polyline; `FACILITY = Sidewalk`: 3,777 features, ~544 km, 98% flagged in county-road right-of-way | **County roads only** | 2026-04-10 | As-is, no warranty, not for engineering | C (county roads only) |
| Carver County | [Open Data Trails and Sidewalks](https://www.arcgis.com/home/item.html?id=84eaf0c9b18f41feaaa4ec94a6fb1bb8) | Polyline, 8,158 trails and sidewalks mixed; compiled from cities | Countywide | Updated 2026-11-29 | Reference only | C: "source and accuracy vary by city", no clean sidewalk flag |
| Dakota County | [Sidewalk and Roadside Trails](https://www.arcgis.com/home/item.html?id=ff15217e699040029d92ae5ff6138e4d) | Polyline, 11,667 features | Countywide | 2026-06-15 | None stated; "for use in webmaps" | C: no field separates sidewalk from trail |

Smaller city layers also turned up (Richfield, Edina, New Hope, Sartell, Waconia, Northfield via Carleton, South St. Paul, Thief River Falls, Moorhead, Alexandria, Worthington). I didn't profile them; several are consultant or plan layers. **[Verified exist; not assessed]**

## What this means for the method

- **Headline measure (side-based, needs presence and absence):** only Minneapolis and St. Paul qualify. St. Paul's `SIDE` is ODD/EVEN address side, not left/right. That fits ADR-0004, which already counts street sides rather than left/right, but the join has to match by street name and cross streets, or by geometry, not by side label. **[Inferred]** About 3% of St. Paul segments have a null or odd `SIDE` value (481 null, 78 N/A). **[Verified]**
- **St. Paul is a strong test of transfer.** R1 predicted St. Paul at borderline A/B. Running the WP0.3 pipeline there is the cleanest check of whether the 91.9% Minneapolis result holds in a second city with an independent reference. **[Inferred]**
- **Polygon sources (Ramsey, Scott, Bloomington) need a different check:** "is there an OSM sidewalk within X m of a sidewalk polygon" for recall, and "does OSM claim a sidewalk where no polygon exists" for precision. They can't give a per-side count without first deriving centerlines. **[Inferred]**
- **Presence-only lines (Duluth, St. Cloud, Rochester, Brooklyn Park, Minnetonka, MnDOT)** support the R2 grade A condition "recall ≥ 90% vs city layer". They can't confirm absence. **[Inferred]**
- **Vintage risk is lower than Minneapolis.** Ramsey's polygons come from 2024 imagery, and St. Paul's segments were updated in 2024. Minneapolis's edges are mostly from 1989-1991. **[Verified dates]**

## Suggested next steps (for Vincent to approve)

1. Add St. Paul (sidewalks + gaps) to the data manifest as the second reference, Public Domain, with the disclaimer copied in. Then rerun the WP0.3 completeness pipeline for St. Paul in Claude Code.
2. Add Ramsey County SW polygons as the suburban recall/precision check (Roseville, Maplewood, etc.). Before republishing anything derived from it, read the full metadata "Resource Constraints".
3. Treat every other layer as validation-only until its license is confirmed. A short email to each GIS office would settle it, but that is outward-facing, so it's Vincent's call.
4. Note for plan section 5: no regional (Met Council) or Hennepin-wide sidewalk layer exists, so outside Minneapolis, St. Paul and Ramsey County, OSM remains the only consistent source.

## Sources

All read Nov 30, 2026, through the ArcGIS REST API (item records, layer schemas, counts, geometry):
- St. Paul open data portal DCAT feed: https://information.stpaul.gov/api/feed/dcat-us/1.1.json
- Ramsey County open data DCAT feed: https://data-ramseygis.opendata.arcgis.com/api/feed/dcat-us/1.1.json
- Dataset links in the table above
- Metro Transit sidewalk network data pilot (2019), cited in R1: https://www.metrotransit.org/Data/Sites/1/media/tod/sidewalknetworkdatapilot_final_tod_2019.12.16.pdf
