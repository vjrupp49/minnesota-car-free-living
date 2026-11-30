# R2: What "sidewalk completeness" means, and how to measure it

Nov 27, 2026 · for the Minnesota Car Free Living plan, WP0.3 · proposed as **ADR-0003** (status: Proposed, awaiting Vincent)

**Tags:** **[Verified]** = read in a primary source on the date above. **[Inferred]** = reasoning, not checked. **[Decision]** = a choice this memo proposes; change it in the ADR if you disagree.

## Bottom line

1. **Sidewalk completeness measures the map, not the city.** It is the share of street *side-length* where OpenStreetMap says what is there (a sidewalk, no sidewalk, or a separately drawn sidewalk). It is not the share of streets that *have* sidewalks; that is a separate walkability indicator (domain E). A street tagged `sidewalk=no` on both sides is fully complete. **[Decision]**
2. **Name and formula.** *Sidewalk Status Coverage* (SSC) for an area:

   ```
   SSC = known side-length / in-scope side-length
   ```

   Every in-scope street has a left side and a right side. A side is *known* if a tag on the street states its status, or if a separately drawn sidewalk runs along that side. **[Decision]**
3. **"Complete enough" = grade A**: SSC at least 90% overall, at least 80% on both arterials and local streets, at least 20 km of in-scope street, and (where a city sidewalk layer exists) at least 90% recall against it. In a grade A area, an unknown side may be scored as "no sidewalk". Everywhere else, an unknown side is *unknown* and gets an imputed value plus a lower confidence. **[Decision]** This turns R1's rule ("missing OSM sidewalk = unknown, not absent, unless the area's grade is A") into something code can test.
4. **Expected result** from R1's bounding-box numbers: Minneapolis likely A, St. Paul borderline A/B, most suburbs and regional cities C, small towns D. **[Inferred]**; the WP0.3 run decides.

## 1. Why completeness is measured per side, by length

- OSM records sidewalks two ways: as tags on the street (`sidewalk=*`), or as their own ways (`highway=footway` + `footway=sidewalk`) next to it. Minneapolis mostly does the second. A metric that reads only tags undercounts Minneapolis; one that reads only drawn sidewalks undercounts Woodbury (R1). So the metric must merge both. **[Verified, R1 + OSM wiki]**
- Counting by side, not by street, matters because "one side only" is common on suburban collectors, and it is exactly what a pedestrian cares about. **[Inferred]**
- Counting by length, not by object, avoids bias from how mappers split ways. The same choice is made in a 2025 nationwide count for Germany (kumakyoo's diary: street-km on primary to unclassified roads in urban areas; result: about 3/4 of urban street sidewalks unmapped). **[Verified]**
- Nichols et al. 2026 found OSM sidewalks have 99% positive predictive value but 30% recall in Maryland. So a present tag can be trusted; an absent tag cannot. Completeness is what tells us whether absence means anything. **[Verified, R1]**

## 2. Which streets count (the denominator)

**In scope** (OSM `highway=`): `trunk`, `primary`, `secondary`, `tertiary`, `unclassified`, `residential`, `living_street`. **[Decision]**

- `trunk` is included because many Minnesota trunk roads are urban arterials with sidewalks (state highways through towns). It is dropped when `motorroad=yes`, `foot=no`, or `access=no`. **[Inferred]**
- Reported in two class groups: **arterial** = trunk, primary, secondary, tertiary; **local** = unclassified, residential, living_street.

**Out of scope:**

| Excluded | Why |
|---|---|
| `motorway`, `motorway_link`, all `*_link` ramps | Pedestrians are banned or ramps are short connectors; including them would penalize areas with freeways |
| `service` (alleys, driveways, parking aisles, drive-throughs) | Sidewalks are not expected; Minneapolis alone has thousands of alley ways that would swamp the denominator **[Inferred]** |
| `track`, `path`, `footway`, `cycleway`, `pedestrian`, `steps`, `bridleway` | Not streets; these are the sidewalks and paths themselves |
| `construction`, `proposed`, `abandoned`, `razed` | Not open |
| `access=private` or `access=no` | Not public streets |
| `area=yes` | Squares, not linear streets |

**Divided roads.** When a road is drawn as two one-way carriageways (`oneway=yes` on trunk, primary or secondary), count only the right-hand side of each (the outer edge, given US right-hand drawing order). The median sides are not walkable edges. **[Decision]** Rare reversed cases are a known small error.

**Rural roads.** Sidewalks are not expected on most of the 168,000+ rural road ways, so grading them would just measure that nobody tagged `sidewalk=no` on farm roads (OSM commenters say they would not). Only streets inside an **urban mask** are graded: the union of Census 2020 incorporated places and 2020 Urban Areas (TIGER, public domain). Streets outside it are reported as "rural, ungraded"; scoring treats them as "no sidewalk, shoulder walking" with a stated assumption. **[Decision]** This keeps small towns (often below the 5,000-person Urban Area cut) in scope through their city limits.

## 3. How each side gets a status

**Step 1, tags.** For each side, read the most specific tag present: `sidewalk:left` / `sidewalk:right` first, then `sidewalk:both`, then `sidewalk`. **[Verified, OSM wiki Key:sidewalk, edited 23 Oct 2026]**

| Tag value | Left | Right | Note |
|---|---|---|---|
| `sidewalk=both` | yes | yes | |
| `sidewalk=left` / `right` | yes / no | no / yes | Side relative to the way's drawing direction |
| `sidewalk=no`, `sidewalk=none` | no | no | `none` is deprecated, treat as `no` |
| `sidewalk=separate` | separate | separate | Wiki says this is ambiguous about which side; step 2 checks the geometry, and a side with no drawn sidewalk found becomes `separate-unconfirmed` (still known) |
| `sidewalk=yes` | yes? | yes? | Ambiguous: "one or both sides". Count both sides as known, flag `ambiguous`; report the share so it is visible |
| `sidewalk=lane` | lane | lane | Pedestrian lane on the road; known, not a sidewalk |
| `sidewalk:<side>=yes/no/separate/lane` | as given | as given | Most specific, wins |
| `foot=use_sidepath` (no sidewalk tag) | separate | separate | A side path exists; step 2 places it |
| Other values (`shared`, `seperate`, typos) | unknown | unknown | Count in a `bad_tag` column for mapper feedback |

If `sidewalk` and `sidewalk:both` both appear (the German count calls this "invalid"), the most specific still wins and the way is logged.

**Step 2, geometry.** For each side still unknown (or `separate` on an untagged side), look for a drawn sidewalk alongside it:

- **Candidates:** `highway=footway` + `footway=sidewalk`; plus `highway=footway|path|cycleway` with `is_sidepath=yes`, or with no `name` and `foot` not `no` (suburban side paths drawn as cycleways, R1's Woodbury note). Exclude `footway=crossing`.
- **Sampling:** walk along each street every 10 m (projected to NAD83 / UTM 15N, EPSG:26915). At each sample point, look perpendicular to each side.
- **Match rule:** a candidate counts for that sample on that side if it lies 2 to 20 m from the centerline on that side (2 to 30 m for trunk and primary, which are wider), and its bearing is within 20 degrees of the street's. **[Decision]** Side = sign of the cross product between the street direction and the vector to the candidate.
- **Result:** known side-length = sum of matched sample spacing. A side is `yes (drawn)` where matched.
- Sensitivity check in the WP0.3 run: report SSC at 15, 20 and 25 m. If it moves more than 3 points, revisit the buffer.

**Step 3, what stays unknown.** Every remaining sample side is unknown.

## 4. What to report per area

Areas for WP0.3 are every Minnesota incorporated place (TIGER places), plus the urban part of each township. Later, the same code runs on H3 resolution 8 hexagons (about 0.7 km²) for the confidence layer, because a city-wide average hides gap neighborhoods. **[Decision]**

| Column | Meaning |
|---|---|
| `area_id`, `name`, `area_type` | GEOID, name, place / township / hex |
| `street_km`, `side_km` | In-scope centerline km, and side-km (about 2x, less for divided roads) |
| `ssc` | Known side-km / side-km (the headline) |
| `ssc_tags`, `ssc_geom` | Share known from tags only, and added by geometry only |
| `ssc_arterial`, `ssc_local` | SSC by class group |
| `share_ambiguous` | Side-km known only from `sidewalk=yes` or unconfirmed `separate` |
| `presence_known` | Of known side-km, the share with a sidewalk (this feeds domain E, not the grade) |
| `bad_tag_km` | Length with unreadable sidewalk values |
| `val_recall`, `val_precision` | Against a city sidewalk layer, where one exists (section 5) |
| `grade` | A to D (section 6), or `ungraded` |
| `osm_extract_date` | Geofabrik extract timestamp |

## 5. Ground truth where we have it

Where a city or county sidewalk layer has a usable license (Minneapolis first; Scott County if its license allows; R1 section 4):

- **Recall** = share of the city layer's sidewalk length that falls on a side OSM marks `yes`, drawn or tagged (buffer the city layer by 10 m).
- **Precision** = share of OSM `yes` side-length that the city layer confirms.
- **Status agreement** on known sides (yes vs no) is the number grade A needs.

## 6. Grades and the "complete enough" threshold

| Grade | Rule (all conditions) | What scoring does with an unknown side |
|---|---|---|
| **A** | `ssc` ≥ 90%, `ssc_arterial` ≥ 80% and `ssc_local` ≥ 80%, `street_km` ≥ 20, and where ground truth exists, recall ≥ 90% | Treat as "no sidewalk" |
| **B** | `ssc` 75% to 90% | Impute from context (street class, housing era, density, neighbors); medium confidence |
| **C** | `ssc` 40% to 75% | Impute; low confidence; OSM `no` is still trusted, OSM absence is not |
| **D** | `ssc` < 40% | Ignore OSM absence entirely; impute everywhere; low confidence shown on the map |
| ungraded | `street_km` < 20, or rural | Small places inherit the grade of their county's urban streets, flagged; rural uses the rural assumption |

**Why 90%.** At 90%, at most 1 in 10 side-km is a guess, so a top-ranked address cannot owe its rank mostly to unknown sides. It is also where the core cities sit today on R1's tag-only count (Minneapolis 90%, St. Paul 84%), so A is reachable but not free. **[Decision, Inferred reasoning]** The 80% class floor stops a city from passing on well-tagged residential streets while its arterials, where crossings and crashes matter, are blank. The 20 km floor stops a tiny town with five tagged streets from getting an A.

**Why not use only presence.** A presence share ("80% of sides have sidewalks") mixes "the city lacks sidewalks" with "nobody mapped them", which is exactly the bias Nichols et al. found (lower recall in low-density and higher-minority tracts). Separating SSC from presence keeps that bias visible instead of turning it into low scores.

## 7. Implementation notes for Claude Code (ADR-0003)

1. Inputs: Geofabrik `minnesota-latest.osm.pbf` into the cache at `C:\Users\vjrup\mcfl-data`; TIGER 2020 places and urban areas; optional city sidewalk layers. Record all in `data/manifest`.
2. Tools: `pyrosm` or `osmium` + `geopandas` + `shapely` (STRtree for candidate search). No paid tools.
3. Module: `pipeline/audit/sidewalk_completeness.py` with three pure functions (`side_status_from_tags`, `match_sidepaths`, `aggregate`) so each is unit-tested.
4. Tests with tiny hand-made fixtures, one per row of the step 1 table, plus: a divided road, a street with sidewalk drawn on one side, a sidewalk 25 m away (no match), a perpendicular footway (no match), a cycleway side path (match).
5. Config: every number marked **[Decision]** (buffers, angle, thresholds, road classes) lives in `config/` so another state can change it without code edits.
6. Output: `outputs/audit/sidewalk_completeness_{area_type}.parquet` + a CSV, and a short summary table for the WP0.3 data register.
7. CI test region: one small city (the plan's tiny test region).

## 8. Open choices for Vincent

- Is 90% the right bar for grade A, or would you rather start at 85% and tighten after the Minneapolis validation?
- Should `sidewalk=yes` (ambiguous side) count as known? Proposed: yes, with the share reported.

## Sources (opened 2026-11-25 to 2026-11-27)

- OSM wiki, [Key:sidewalk](https://wiki.openstreetmap.org/wiki/Key:sidewalk) (edited 23 Oct 2026)
- OSM wiki, [Tag:sidewalk=separate](https://wiki.openstreetmap.org/wiki/Tag:sidewalk=separate)
- OSM wiki, [Key:footway](https://wiki.openstreetmap.org/wiki/Key:footway) (edited 1 Nov 2026; includes `is_sidepath`)
- kumakyoo, [Coverage of Sidewalks in Germany](https://www.openstreetmap.org/user/kumakyoo/diary/407487), OSM diary, 23 Sep 2025
- Nichols, Groth & Quinn 2026, [Prev Chronic Dis 23:260255](https://www.cdc.gov/pcd/issues/2026/26_0255.htm)
- Omar et al. 2022, [arXiv 2210.02350](https://arxiv.org/abs/2210.02350)
- R1 memo: [R1_osm_completeness_minnesota.md](2026-11-25-r1-osm-completeness-minnesota.md)

OSM data © OpenStreetMap contributors, ODbL.
