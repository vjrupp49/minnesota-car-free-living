# OSM sidewalk completeness in Minneapolis

Work package: WP0.3. Measure: [ADR-0004](../decisions/0004-sidewalk-completeness-measure.md).
Grade thresholds: [ADR-0003](../decisions/0003-sidewalk-completeness-grade-a.md).

## Accepted result
**Minneapolis: 91.9%, grade A.** Accepted as the WP0.3 result on 2026-11-29. Quote it together with
all four of these:

- **Measure** ([ADR-0004](../decisions/0004-sidewalk-completeness-measure.md), provisional): the
  share of the sidewalk sides the city records that OSM shows, counting only separately drawn
  `footway=sidewalk` ways.
- **50% rule:** a side counts if at least half of its checks, about every 10 m, find a sidewalk.
- **Margin:** 1.9 points over the 90% bar. Requiring sidewalk at 90% of checks gives 89.7%, which is
  not an A.
- **Park Board gap:** streets owned by the Park Board score 43.7%, against 94.5% for city-owned
  streets.

## Question
How complete is OpenStreetMap (OSM) sidewalk mapping in Minneapolis compared with the city's own
published sidewalk data?

## Sources
All files were retrieved on 2026-11-29. Checksums and attributions are in `data/manifest.yaml`.

- [Geofabrik Minnesota extract](https://download.geofabrik.de/north-america/us/minnesota.html),
  dated file `minnesota-261101`, accessed 2026-11-29. License: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- [PW_Planimetric_Lines](https://www.arcgis.com/home/item.html?id=a35dcee707854e5194fa86056a0a665a),
  City of Minneapolis, accessed 2026-11-29 (layer data last edited 2026-08-19). Public and boulevard
  sidewalk edges only (321,506 lines). License: CC0, with disclaimers of accuracy and liability.
- [PW_Street_Centerline](https://www.arcgis.com/home/item.html?id=ec28f7083c9346bf8a9fe44f8546c055),
  City of Minneapolis, accessed 2026-11-29 (layer data last edited 2026-11-20). 13,021 street
  segments. License: CC0, with the same disclaimers.
- [Census TIGER/Line 2025 places, Minnesota](https://www2.census.gov/geo/tiger/TIGER2025/PLACE/tl_2025_27_place.zip),
  accessed 2026-11-29, for the city boundary. US Government work; the Bureau asks to be cited
  ([technical documentation](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2021/TGRSHP2021_TechDoc_Ch1.pdf),
  2021 edition, found by search on 2026-11-29).

To rebuild the findings, except the edge source dates and the section headed "Extra checks":

```
uv run python -m pipeline.ingest.fetch --state MN
uv run python -m pipeline.sidewalks.completeness --state MN --area minneapolis
```

Results go to `<data_root>/processed/sidewalk_completeness/minneapolis/`: `results.json`, plus
`segments.geojson` and `segments.csv` with one row per street segment. The segment files are derived
from OSM, so treat them as ODbL. A second download of the street layer on the same day gave an
identical checksum. The other three downloads were not repeated.

## Findings

### Headline
**OSM level 1 covers 91.9% of the sidewalk sides the city records** (2,818 of 3,065 side-km; a
side-km is one kilometre of one side of a street). That is 90% or more, so it is **grade A on the
ADR-0004 measure**, in which a side counts if at least 50% of its checks find a sidewalk. It clears
the 90% bar by 1.9 points. Coverage is uneven: Park Board streets score 43.7% and city-owned
streets 94.5%. The grade means sides are present, matched by count. It says nothing
about left or right, width, condition, gaps shorter than half a segment, crossings or accessibility.

Read it with the caveats below: one setting can remove the margin.

**Level 3 is a sensitivity figure only (95.6% overall).** It is not part of the headline and gets no
grade; the same applies to every level 3 number below. It adds untagged `highway=footway` ways only.
Cycleways and `highway=path` shared paths are not in it. Whether untagged footways and shared paths
count as walkable is decided in WP1.2, after a small sample check.

### Street sides (measure A)
12,522 segments (1,790 km of street).

| OSM level | Coverage of city sides | Segments with the same side count | Segments where OSM has more | Segments where OSM has fewer |
| --- | --- | --- | --- | --- |
| 1: `footway=sidewalk` (headline) | **91.9%** | 84.8% | 418 | 1,483 |
| 2: level 1 + street `sidewalk=*` tags | 92.1% | 84.8% | 435 | 1,471 |
| 3: level 1 + untagged footways (sensitivity only) | 95.6% | 89.2% | 515 | 843 |

Level 1 by segment count (rows: city; columns: OSM):

| City \ OSM | 0 | 1 | 2 |
| --- | --- | --- | --- |
| 0 | 656 | 124 | 53 |
| 1 | 224 | 1,053 | 241 |
| 2 | 293 | 966 | 8,912 |

- **Street tags add almost nothing here.** Only 151 of the 25,734 OSM street ways read carry a tag
  that counts at level 2. The extract has 23,171 `footway=sidewalk` ways in the search area.
- **Distance checked:** at 20, 25 and 30 m, level 1 is 91.7%, 91.9% and 92.2%.
- **Left out:** 499 segments (208 km): 266 ramps, 119 interstate segments, 55 with a blank count,
  48 outside the boundary and 11 nonexistent roads.
- **Partial gaps:** the 61 segments the city flags score 73.2%. Without them the headline is 92.0%.
  They are included in the headline.

By road owner:

| Owner | City side-km | Level 1 | Level 2 | Level 3 |
| --- | --- | --- | --- | --- |
| City | 2,621 | 94.5% | 94.6% | 97.5% |
| County | 263 | 90.9% | 91.1% | 93.6% |
| Park Board | 119 | 43.7% | 44.8% | 65.3% |
| State | 44 | 86.6% | 86.6% | 86.6% |
| University of Minnesota | 11 | 61.2% | 69.0% | 70.5% |
| Private | 4 | 61.5% | 61.5% | 83.7% |
| US Navy (the city's label) | 2 | 54.4% | 54.4% | 69.0% |

### Edge matching (measure B, cross-check)
Share of 5,031 km of public and boulevard sidewalk edge with an OSM sidewalk line nearby. Level 2 has
no geometry of its own, so it does not apply.

| OSM level | within 3 m | within 5 m | within 8 m |
| --- | --- | --- | --- |
| 1 | 92.6% | **94.1%** | 94.5% |
| 3 | 95.9% | 97.4% | 97.7% |

At 5 m and level 1, ordinary and boulevard edges score about the same (94.1% and 94.6%). At 3 m
boulevard edges drop to 85.5%.

Both measures put level 1 in the low-to-mid 90s. They are not directly comparable: B asks only whether
OSM is near old city edges, and cannot see sidewalks that are missing from those edges.

### The cross-check data is old
About three quarters of the downloaded edge records (243,904 of 321,506) have source dates from
**1989 to 1991** and the source `HORIZONS-PHOTOGRAMMETRY`. Most of the rest with a date fall between
1996 and 2011; a few thousand run to 2018, and 3,936 have none. The layer's 2026 edit date does not
mean the features were updated. These counts come from a one-off tally of the raw file's `SOURCE_DATE`
field. This corrects the impression given in the WP0.3 proposal, which only
reported the latest dates.

### Checking the city's sidewalk count
`NUM_WALKS` has no published definition. We read it as the number of sides with a sidewalk, and tested
that by applying the side method to the city's own edge lines, on all scored segments:

| City count \ sides from city edges | 0 | 1 | 2 |
| --- | --- | --- | --- |
| 0 | 705 | 96 | 32 |
| 1 | 167 | 1,161 | 190 |
| 2 | 186 | 475 | 9,510 |

They agree on **90.8%** of segments (90.7% to 90.8% at 20 to 30 m). This supports the reading, but both
come from the same publisher and the edges are old, so it is not independent proof. No aerial imagery
or field check was done. On the segments where the two city sources agree, level 1 coverage is 95.0%.
That subset probably leaves out harder streets, so it is not a better estimate than the headline.

### Extra checks (not part of the approved measure)
These were one-off scripts run after seeing the result, so the pipeline does not rebuild these
numbers. To repeat the first table, change the settings in `config/sidewalk_completeness.yaml`.

#### How firm is grade A?
Level 1, changing one setting at a time:

| Setting (approved or chosen value) | Tried | Level 1 | Grade A? |
| --- | --- | --- | --- |
| Share of checks needed to count a side (50%) | 60%, 70%, 80% | 91.7%, 91.4%, 90.9% | yes |
| | **90%** | **89.7%** | **no** |
| Skip at each segment end (15 m) | 5, 10, 25 m | 91.9% each | yes |
| Boundary tolerance (30 m) | 0, 100 m | 92.0%, 91.8% | yes |

The grade survives every change tried except requiring sidewalk along 90% of a side. The 50% rule is
lenient: a side with sidewalk on only half its checks counts as complete.

Dropping Park Board streets would raise level 1 to 93.9%. They stay in: the headline covers all
owners.

#### Why OSM falls short where it does
Level 1 misses 247 side-km. For some of these, another kind of OSM path runs along a side that level 1
did not count:

| Owner | Missed side-km | With another OSM path there | Of which, by type (types can overlap) |
| --- | --- | --- | --- |
| City | 143 | 102 | untagged footway 78, cycleway 15, crossing 8, path 3 |
| Park Board | 67 | 59 | cycleway 50, untagged footway 24, path 1 |
| University of Minnesota | 5 | 3 | cycleway 1, untagged footway 1 |

So much of the shortfall may be **tagging rather than unmapped pavement**. This is not confirmed: a
cycleway or path beside a parkway may be a bike-only trail, not a place to walk. We did not check
access tags or imagery.

Separately, for 94 of the 247 missed side-km, the city's own edge lines show no more sides than OSM
does. There the city count may be wrong, or its edges incomplete.

## Limits
- One city. Nothing here says how complete OSM is elsewhere in Minnesota. Minneapolis is likely to be
  better mapped than most places (plan section 11), though this analysis did not test that.
- Sides are matched by count, because the city count does not say left or right. An OSM sidewalk on
  the wrong side can cover a city sidewalk.
- A ray up to 25 m long could pick up a sidewalk that belongs to something else nearby. Stable results
  at 20 m suggest this has a small effect on the total.
- OSM extra sides do not offset missing ones, and are not proof of an OSM error.
- We did not check whether OSM mappers used city data or the same imagery. If they did, the comparison
  is less independent than it looks.
- The settings are this project's own choices, not a published standard.

## Decisions (2026-11-29)
1. **Result:** 91.9% (grade A) is accepted for Minneapolis, to be reported as set out under
   [Accepted result](#accepted-result).
2. **Exactly 90%** earns an A. Grade B is 75% to under 90% (ADR-0003).
3. **The measure** (ADR-0004) is provisional. It and the implementation choices listed there will be
   revisited at WP0.5 pre-registration, before any ranking is published.
4. **Untagged footways and shared paths** stay out of the headline. The 95.6% sensitivity figure
   covers untagged footways only. Whether untagged footways and shared paths count as walkable is
   decided in WP1.2, after a small sample check, on imagery or on foot (it could join the WP2.3 field
   audit). This matters most beside parkways.

## Still open
- **Other areas:** a headline like this needs a city layer with a sidewalk count per street. Which
  other Minnesota cities publish one is unknown; the plan's inventory of city sidewalk layers is
  still open.

### Updates for the living plan
- Section 5: the two Minneapolis layers used here are CC0 (with disclaimers), no longer "unchecked".
  Hennepin and other cities' layers were not checked.
- Section 5: in what we searched, Minneapolis publishes no sidewalk centerlines. It publishes edge
  lines, mostly with source dates from 1989 to 1991, and a sidewalk count on street centerlines. The
  catalog search was partial.
- Section 11: the first completeness measurement for the top risk exists, for Minneapolis only.
