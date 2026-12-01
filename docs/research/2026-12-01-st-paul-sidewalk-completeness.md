# OSM sidewalk completeness in St. Paul

Work package: WP0.3 follow-up (R3, next step 1). Measure: [ADR-0004](../decisions/0004-sidewalk-completeness-measure.md).
Grade thresholds: [ADR-0003](../decisions/0003-sidewalk-completeness-grade-a.md).

## Result (proposed, not yet accepted)
**St. Paul: 89.4%, grade B.** That is **0.58 points below the 90% bar for grade A**. Quote it together
with all of these:

- **Measure** (ADR-0004, provisional): the share of the city's sidewalk sides that OSM shows as
  separately drawn `footway=sidewalk` ways. A side counts if at least half of its checks, about every
  10 m, find a sidewalk (the 50% rule).
- **The city's sides are derived, not recorded.** St. Paul publishes sidewalk lines but no sidewalk
  count per street, so each street's sides are those where at least half of the checks find a city
  sidewalk line. This is **not like-for-like with Minneapolis (91.9%, grade A)**, whose count is
  recorded. The same derivation applied to Minneapolis gives 94.4%, 2.4 points higher (see
  [Calibration](#calibration-the-derived-method-in-minneapolis)).
- **Margin:** 0.58 points under the bar. At a reach of 20, 25 and 30 m the figure is 89.9%, 89.4% and
  89.3%, so it stays a B at each.
- **Not yet accepted.** The Minneapolis result was accepted by Vincent on 2026-11-29; this one has not
  been.

## Question
How complete is OpenStreetMap (OSM) sidewalk mapping in St. Paul compared with the City's own
sidewalk data, measured as in Minneapolis?

## Sources
All files were retrieved on 2026-12-01 by `pipeline/ingest/fetch.py`; checksums, terms and
attributions are in `data/manifest.yaml`. The OSM extract and the city boundary are the ones used for
Minneapolis (Geofabrik `minnesota-261101`; Census TIGER 2025 places, St. Paul is GEOID 2758000).

| Layer | Used for | Records | Layer data last edited | Terms |
| --- | --- | --- | --- | --- |
| [Sidewalks](https://www.arcgis.com/home/item.html?id=f043cdd6b45c44339c7f2a25be3a824b), City of Saint Paul Public Works | the city's sidewalks | 16,132 lines, all Active | 2025-04-04 | "Public Domain", plus an as-is disclaimer that must be included with any copy |
| [Sidewalk Gaps](https://www.arcgis.com/home/item.html?id=56ae4e6cb95845978dd33fe5e5d6e2c8) | a check only | 6,276 lines, all Not Built | 2023-05-04 (snapshot of 2023-04-28) | **No license stated** (`UNVERIFIED`) |
| [Streets Unformatted](https://www.arcgis.com/home/item.html?id=7c1a375b08db47e09f855770c59892bc) | the street reference | 13,318 centerlines | 2026-01-21 | **No terms stated** (`UNVERIFIED`) |

The Gaps layer and the street layer are used for comparison only; their geometry must not be
republished until the City confirms its terms. R3 had marked the Gaps terms as not read; they do not
say public domain anywhere (item, metadata, service, or the file-geodatabase copy). The raw files are
in `data_root`, not in the repository.

To rebuild:

```
uv run python -m pipeline.ingest.fetch --state MN
uv run python -m pipeline.sidewalks.completeness --state MN --area st_paul
```

Results go to `<data_root>/processed/sidewalk_completeness/st_paul/`. The segment files are derived
from OSM, so treat them as ODbL, and they also carry the St. Paul street geometry (see the terms above).

## What was checked before coding
R3 and the plan describe St. Paul as having block-face sidewalks plus a gaps layer. The live layers
confirm that and show what is missing for ADR-0004:

- No per-street sidewalk count. ADR-0004 says the headline needs one, and that geometry-only numbers
  are not comparable with it. Vincent chose to derive the city's sides from the lines and to report
  the result as derived (the choices are recorded in ADR-0004).
- The Gaps layer has no street name, cross streets or side; only `Status`.
- The Sidewalks layer's `SIDE` is the address side, null on 481 records and `N/A` on 78. It is not
  used by the method.

## Findings

### Headline
**OSM level 1 covers 89.4% of the city's sides** (1,938.6 of 2,167.9 side-km), on 12,388 street
segments (1,577.5 km of street). That is under 90%, so it is **grade B on the ADR-0004 measure**
(75% to under 90%, ADR-0003), with the city's sides derived as described above.

### Street sides, three OSM levels
| OSM level | Coverage of city sides | Segments with the same side count | Segments where OSM has more | Segments where OSM has fewer |
| --- | --- | --- | --- | --- |
| 1: `footway=sidewalk` (headline) | **89.4%** | 84.1% | 457 | 1,515 |
| 2: level 1 + street `sidewalk=*` tags (sensitivity) | 89.4% | 84.0% | 471 | 1,511 |
| 3: level 1 + untagged footways (sensitivity only, no grade) | 93.2% | 87.3% | 609 | 965 |

Level 3 is a sensitivity figure only, as in Minneapolis. It adds untagged `highway=footway` ways, and
nothing else: cycleways and `highway=path` shared paths are not counted at any level. Only 90 of the
22,409 OSM street ways read carry a street tag that counts at level 2.

Level 1 by segment count (rows: city sides derived; columns: OSM):

| City \ OSM | 0 | 1 | 2 |
| --- | --- | --- | --- |
| 0 | 2,621 | 162 | 85 |
| 1 | 489 | 1,507 | 210 |
| 2 | 261 | 765 | 6,288 |

- **Distance checked:** at 20, 25 and 30 m, level 1 is 89.9%, 89.4% and 89.3% (level 3: 93.5%, 93.2%,
  93.2%). The city's sides and OSM move together.
- **Short segments:** 1,346 segments of 30 m or less are judged from one check. Without them level 1
  is 89.5%.
- **Left out:** 408 ramp segments (64.7 km), 311 interstate (57.1 km), 177 retired or out of service
  (13.3 km), 26 alley (3.1 km), 7 outside the boundary (2.5 km) and 1 with no geometry.

By street owner (the street layer's owner; it has no Park Board code):

| Owner | City side-km | Level 1 | Level 2 | Level 3 |
| --- | --- | --- | --- | --- |
| City (SPPW) | 1,845.8 | 90.1% | 90.1% | 93.8% |
| Ramsey County | 226.1 | 84.3% | 84.4% | 89.0% |
| State | 81.4 | 93.3% | 93.4% | 94.1% |
| Private | 10.7 | 55.2% | 55.2% | 67.9% |
| Blank | 4.0 | 72.4% | 72.4% | 73.8% |

### Not Built gaps (a check only)
The 511 km of recorded gaps do not change the headline (only recorded sidewalk lines define city
sides). As a check, an OSM level 1 sidewalk lies within 5 m of 6.3% of the gap length (4.6% within 3 m,
8.6% within 8 m; level 3: 6.9% within 5 m). A recorded sidewalk line lies within 5 m of 6.2% of it
(4.6% and 8.2% at 3 and 8 m). So OSM rarely draws sidewalks where the city says none were built, and a
small share of the 2023 gaps now overlaps recorded lines, which may be gaps built since. The 5 m test
cannot tell a sidewalk on the same side from one across the street.

### Calibration: the derived method in Minneapolis
Applying the same derivation to Minneapolis, using the city's edge lines in place of a recorded count,
gives level 1 **94.4%** (level 2 94.5%, level 3 97.3%), against **91.9%** with the recorded count. So
in the one city where both can be computed, deriving the city's sides raised the figure by 2.4 points.
The Minneapolis layer is edge lines (two per sidewalk, mostly from 1989 to 1991), not St. Paul's
block-face lines, so this does not say what St. Paul would score with a recorded count. It does show
the derivation can move a result by more than St. Paul's 0.58-point margin. The Minneapolis headline
is unchanged: 91.9%, grade A.

## Limits
- One more city. St. Paul is better mapped than most of Minnesota is likely to be.
- The city's sides are derived with this project's checks. Left and right are not matched, only the
  number of sides, so an OSM sidewalk on the wrong side can cover a city sidewalk.
- The street reference is a third source with no stated terms. Interstates are identified by route
  code `01`, which the City does not document here; ramps and alleys by street name. A different rule
  could move the figure, and its effect on a result 0.58 points from the bar was not tested.
- The one-off sensitivity checks made for Minneapolis (for example requiring sidewalk on 90% of
  checks) were not run for St. Paul.
- We did not check whether OSM mappers used City data or the same imagery.
- The city lines are dated 2025 and the 2023 gaps may have been built since.

## Decision needed
1. Accept or not the St. Paul figure (89.4%, grade B, derived city sides), and in which words it is
   quoted.
2. Whether ADR-0004's consequence ("needs a per-street sidewalk count") should be reworded at WP0.5, now
   that a derived figure exists. This memo does not change it.
3. The City's terms for the Gaps and street layers (an email to the GIS office is outward-facing, so
   Vincent's call).

## Follow-ups
- **Ramsey County** 2024 sidewalk polygons are the next reference (R3). They are not in this change.
- Updates for the living plan (the plan is edited in the planning project): section 5 and the decision
  log still list St. Paul as "not yet in the manifest"; the Gaps terms are now read (no license
  stated).
