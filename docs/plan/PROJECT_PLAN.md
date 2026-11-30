# Minnesota Walkability Project: Living Plan

Nov 30, 2026 · @Vincent

## How to use this plan

This is plan v0.4: the research is done at survey depth, the repo is public, the first sidewalk completeness measurement (Minneapolis) is in (there are no livability scores or rankings yet), and every section is tagged with how settled it is, so we can deepen one section at a time without rewriting the rest.

**Status tags** (at the start of each section):

- **\[FIRM\]** researched and unlikely to change without new evidence.
- **\[DRAFT\]** a reasoned first pass; expect edits after a dedicated research sprint.
- **\[SPECULATIVE\]** an idea or hypothesis; must go through a research sprint before anyone builds on it.

**How it changes.** Each change bumps the version (v0.1 to v0.2 for a section rewrite, v0.1.1 for a fix) and adds one row to the Changelog at the end. Any choice that closes off alternatives goes into the Decision log with its reason, so we never re-argue a settled question by accident. When the repo exists, this doc is exported to `docs/plan/PROJECT_PLAN.md` and decisions become numbered files in `docs/decisions/` (the ADR pattern: Architecture Decision Records).

**Working rhythm.** Each section ends in a research backlog. A research sprint picks one backlog, produces a short memo in `docs/research/`, then updates that section's tag from SPECULATIVE to DRAFT or DRAFT to FIRM.

## 1. Charter

**\[DRAFT\]** The project answers one headline question at three scales, "What is the most car-free-livable address in Minneapolis, the Twin Cities, and Minnesota?", with an open, reproducible method that any state can rerun.

**Project identity \[FIRM\].** Name: *Minnesota Car Free Living*. Home: the public repo [github.com/vjrupp49/minnesota-car-free-living](https://github.com/vjrupp49/minnesota-car-free-living), live since WP1.1 (2026-11-29). It is a solo passion project and a portfolio piece, so polish, a clear story and a clean, reproducible repo matter as much as the ranking itself. Budget is near zero: free tools, free static hosting, no paid APIs.

**Working definition.** Walkability here means *how fully a person can live day to day without a car*: reach food, health care, school, work, transit, recreation and civic life on foot (plus transit and wheelchair), safely and comfortably, in every season. The car-free framing is our thesis, and it should be stated as such in the published method.

**Research questions.**

1. RQ1: Which single address scores highest in Minneapolis, in the 7-county metro, and statewide? How sensitive is that answer to the method?
2. RQ2: How do cities, neighborhoods and census geographies rank, and how does that change by persona (see below)?
3. RQ3: What does each place lack? ("Great everything except a grocery store" is a planning finding, not only a score.)
4. RQ4: How does the answer change by season, time of day, and ability (winter, night, wheelchair)?
5. RQ5: Who lives in the most walkable places, and can they afford to? (equity lens)
6. RQ6: Can the same pipeline produce the same answers for another state with only a config change?

**Personas** turn one question into fifty: a car-free adult, a family with kids, an older adult, a wheelchair user, a shift worker who needs night transit, a student, a remote worker. Each persona is a weighting profile over the same indicators.

**In scope:** Minnesota, every residential address; walking, transit and wheelchair modes; an interactive public map; an open method and data repository.

**Out of scope for v1:** biking as a scored mode (shown as a layer only), housing prices as a score input (shown as context), real-time data, a mobile app.

**Success criteria.**

- Every published number regenerates from a clean clone with one command, from documented, versioned sources. (Target, not yet met: today `CONTRIBUTING.md` gives two analysis commands, and the extra sensitivity checks in the WP0.3 memo, including the 89.7% figure, are not rebuilt by the pipeline.)
- The method beats or matches existing indices on at least one external validation target (see section 6).
- A first-time visitor can answer a question like "best walkable neighborhood for a family in St. Paul" in under 60 seconds.
- A second state runs end to end by changing only a config file, plus a list of known gaps.

## 2. Prior work: what exists and what it misses

**\[DRAFT\]** Address-level walkability scores already exist (Walk Score), and so do open national indices (EPA, UMN). None of them combines address scale, an open and reproducible method, winter, safety, sidewalk reality and persona-based weighting. That combination is our gap.

| Prior work | What it does | Unit | Open? | What it misses for us | How we use it |
| --- | --- | --- | --- | --- | --- |
| [Walk Score](https://www.walkscore.com/methodology.shtml) (+ Transit Score, Bike Score) | Distance-decayed points to amenities: full points within a 5-minute walk (0.25 mi), none after 30 minutes; plus block length and intersection density. Transit Score sums route "usefulness" by frequency, mode and stop distance. Bands from 0-24 Car-Dependent to 90-100 Walker's Paradise. City rankings use a grid of points about 500 ft apart, weighted by population. | Address | No. Patented, proprietary weights; API terms apply | Hidden weights and amenity list; no sidewalks, safety, winter, slope, or school assignment; one score for everyone | The benchmark to beat and a validation comparison. Do not scrape it. |
| [EPA National Walkability Index](https://www.epa.gov/smartgrowth/national-walkability-index-user-guide-and-methodology) | Ranks 4 Smart Location Database variables into 20 quantiles: intersection density (D3b, weight 1/3), distance to transit stop (D4a, 1/3), employment mix (D2b\_E8MixA, 1/6), employment and household mix (D2a\_EpHHm, 1/6). Score 1-20; 15.26-20 is "most walkable". Method guide dated June 2021. | Census block group | Yes, federal | Block groups are too coarse for addresses; no amenities (groceries, clinics); relative ranks, not absolute access; aging inputs | A coarse national baseline layer and a sanity check. |
| [UMN Accessibility Observatory: Access Across America](https://conservancy.umn.edu/items/1dfb9387-40e3-4bdb-981e-009144c533ff) | Worker-weighted jobs reachable by walking or rolling (also transit, bike, auto) in 5 to 60 minutes, from every residential block. 10th annual edition covers 2024 ([news](https://www.cts.umn.edu/news-pubs/news/2026/january/access)). | Census block | Yes, but CC BY-NC 4.0 | Jobs only, not groceries or clinics; non-commercial license | Validation target and a reference for our jobs indicator. A local partner worth contacting (it is at the U of M). |
| 15-minute city frameworks, e.g. [Bruno et al., "A universal framework for inclusive 15-minute cities"](https://arxiv.org/html/2408.03794v1) | Walking time (OSRM on OpenStreetMap) from 200 m hexagons to the 20 nearest points of interest in 9 service categories, population-weighted with WorldPop, plus an equity (Gini) measure; public map covers about 10,000 cities at whatif.sonycsl.it/15mincity. | Hexagon grid | Yes (method and OSM data) | Depends on OSM completeness, which varies in Minnesota; no winter, safety or sidewalk quality; global, not tuned locally | Method template for "time to nearest service" and a comparison. |
| Academic indices: Frank et al. walkability index ([Frank et al. 2010, BJSM](https://atl.sites.olt.ubc.ca/files/2011/06/developing-a-walkability-index.pdf)), audit tools (NEWS, MAPS) | Residential density, retail floor-area ratio, intersection density, land-use mix; perceived walkability surveys and street audits | Neighborhood | Methods published | Built for health research, not address ranking | Validated variable choices and citations. Audits suggest a small field-audit sample for ground truth. |
| [OpenSidewalks](https://sidewalks.washington.edu/about) and Project Sidewalk (UW) | Sidewalk-as-network schema in OSM; crowdsourced curb ramp and obstacle labels | Sidewalk segment | Yes | Little or no Minnesota coverage | Schema to adopt for our sidewalk graph; possible community contribution path. |
| Metropolitan Council and city plans (Minneapolis Vision Zero, [Regional Pedestrian Safety Action Plan](https://metrocouncil.org/Transportation/System/Bicycle-and-Pedestrian/Studies/Regional-Pedestrian-Safety-Action-Plan/Regional-Pedestrian-Safety-Action-Plan.aspx)) | Crash analysis, high-injury streets, pedestrian priority areas | Corridor, region | Reports public | Planning documents, not a score | Source of safety logic and local credibility; possible reviewers. |

**Research backlog for this section**

- [ ] Read Walk Score's linked research page and its API terms; record what comparisons are allowed.
- [ ] Fetch the SLD technical guide for input vintages (EPA's 2021 guide does not state them).
- [ ] Read the Access Across America 2024 methodology PDF (network sources, GTFS date).
- [ ] Literature scan: walkability and winter cities; car-free household studies; validation of Walk Score against travel surveys.
- [ ] Look for other address-level open efforts (e.g., national 15-minute or "car-free" maps, Urban Institute, Strong Towns, local journalism rankings of Minneapolis walkability).

## 3. Differentiation: why this is not another Walk Score

**\[DRAFT\]** We win on six things none of the prior work does together.

1. **Open and explainable.** Every score decomposes into named indicators with sources. A user can click an address and see "you lose 14 points because the nearest full grocery is a 23-minute walk."
2. **Car-free, not just walkable.** Walking plus transit plus rolling, judged against the full list of daily needs, including the *assigned* school and primary care.
3. **The walk itself counts.** Sidewalk presence, crossings of high-speed arterials, crash risk, slope, and barriers change the route and the score, not only the straight-line distance.
4. **Winter is a first-class scenario.** A February score with skyways (and their hours), snow-clearing policy and winter transit is a Minnesota-native contribution no national tool offers.
5. **Many questions, one engine.** Personas, time of day, season and ability are weightings and network variants over one dataset, so "best for a wheelchair user at 10 PM in January" is a query, not a new project.
6. **Portable by design.** National-first data (OSM, Overture, Census, GTFS) with state data as optional upgrades means a second state is a config file plus a gaps report.

**What we deliberately do not claim:** a single "true" walkability. We publish a default score, show how much the top-ranked addresses move under other defensible methods, and say so plainly.

## 4. Indicator framework

**\[SPECULATIVE\]** We organize indicators into 9 domains, each answering one plain question about car-free life. Every indicator gets a one-page "indicator card" (template below) before it is computed; that card is the unit of work the brainstorming you described repeats over and over.

| Domain | Plain question | Candidate indicators | Likely quantification |
| --- | --- | --- | --- |
| A. Daily needs | Can I get food and essentials on foot? | Full-service grocery, pharmacy, convenience, hardware, laundromat, bank or ATM, post office | Network walk time to nearest and to the nth nearest (choice), decayed |
| B. Health and care | Can I get care without a car? | Primary care clinic, urgent care, hospital, dentist, childcare, senior services | Walk or walk+transit time to nearest |
| C. Education | Can kids get to school? | Assigned public elementary, middle, high school; library | Walk time to the *assigned* school (attendance boundary), not just nearest |
| D. Work and transit | Can I get to jobs? | Jobs reachable in 30 and 45 min by walk+transit; frequent-transit stop within 10 min; night and weekend service | Cumulative opportunities from GTFS routing at several departure times |
| E. Pedestrian network | Is the walk itself possible? | Sidewalk coverage both sides, crossing gaps, intersection density, block length, detour ratio, barriers (freeways, rivers, rail) | Network metrics on a sidewalk-aware graph |
| F. Safety | Is the walk safe? | Pedestrian crash rate, arterial speed and lane count crossed, lighting | Rates per exposure along routes, not per area |
| G. Comfort and environment | Is the walk pleasant? | Tree canopy along route, noise, slope, shade, air quality | Share of route length meeting a threshold |
| H. Winter and season | Does it work in February? | Skyway and tunnel links, snow-clearing responsibility and policy, heated shelters, winter transit reliability | Seasonal variant of the network and of scores |
| I. Leisure and civic | Is there a life here? | Parks and trails, restaurants and cafes, places of worship, community centers, polling place, gyms | Count within 15 min, weighted by type diversity |

**Context layers, not scored (v1):** rent and home values, demographics, car ownership (ACS), bike network, broadband. They answer "who lives here and can they afford it" without mixing values into the score.

**Indicator card template** (one per indicator, stored in `docs/indicators/`):

- Name, domain, persona relevance
- Why it matters for car-free life, with one citation
- Data source(s), license, vintage, coverage gaps
- Exact definition (what counts as a "grocery store")
- Quantification: nearest, count, or cumulative; decay function; cap
- Known biases and how we test them
- Status: Proposed, Researched, Implemented, Validated

**Hard definitional problems to research first:** what counts as a real grocery store (OSM `shop=supermarket` vs a gas station; USDA and SNAP retailer lists can help), whether an amenity is open when you need it (opening hours), and how to count a skyway that closes at night.

## 5. Data source register

**\[DRAFT\]** The rule is national-first, state-upgrade: every indicator must run on a national open source, and Minnesota sources improve it where they exist. Rows marked *verified* were checked against the publisher's page on 2026-11-25; the rest are from prior knowledge and sit in the backlog.

| Source | Gives us | Scope | License | Cadence | Checked |
| --- | --- | --- | --- | --- | --- |
| OpenStreetMap (Geofabrik extracts) | Street and path network, sidewalks where mapped, amenities, opening hours | Global | ODbL 1.0 (share-alike on derived databases) | Daily | Prior knowledge |
| [Overture Maps](https://docs.overturemaps.org/guides/places/) | Places (about 88M globally, existence confidence 0-1, \~2,300 categories, stable GERS IDs); addresses (126M US points, partial coverage); transportation, buildings | Global | Places: CDLA-Permissive-2.0 or Apache 2.0 by source, no OSM data; transportation and buildings: ODbL; addresses: per-source licenses | Monthly GeoParquet on S3/Azure, find releases via STAC | Verified |
| US Census: ACS 5-year, decennial blocks, TIGER/Line | Population, car-free households, age, income; geographies | National | Public domain | Annual | Prior knowledge |
| Census LEHD LODES | Jobs by block (for job access) | National, gaps by state and year | Public domain | Annual, \~2-year lag | Gaps confirmed via [AAA 2024 notes](https://conservancy.umn.edu/items/1dfb9387-40e3-4bdb-981e-009144c533ff) |
| GTFS feeds (Metro Transit, MVTA, SouthWest, Duluth DTA, Rochester, others) via Mobility Database or Transitland | Routes, stops, schedules | National aggregators | Varies by agency | Weekly to quarterly; archive each feed by date | Feeds exist, licenses unchecked |
| MN Geospatial Commons: Address Points (opt-in open counties), Metro Address Points, Metro Regional Parcels (Year End 2024) | Authoritative address points; parcel land use | Statewide where counties opt in; 7-county metro for parcels | Open terms for opted-in data; check per dataset | Quarterly to annual | Portal now redirects to gis.data.mn.gov (platform moving to Azure web services, [MNIT project](https://mn.gov/mnit/about-mnit/tmf/modernization-of-the-geospatial-commons-platform.jsp)); terms to recheck |
| USDOT National Address Database | Address points | National, state contributions | NAD Access and Usage License | Periodic | License confirmed via Overture attribution |
| City and county planimetrics (Minneapolis [open data](https://www.minneapolismn.gov/government/government-data/open-data/), Hennepin, Scott, Carver, Bloomington sidewalk layers) | Sidewalk edges; in Minneapolis, sidewalk edge lines (source dates mostly 1989 to 1991) and a sidewalk count on street centerlines. A partial catalog search found no Minneapolis sidewalk centerlines | City by city | Varies | Varies | Minneapolis: the two layers used in WP0.3 are CC0, with disclaimers (checked 2026-11-29). Hennepin and other cities' layers: not checked |
| St. Paul Sidewalks + Sidewalk Gaps; Ramsey County sidewalk polygons (R3 memo) | St. Paul: sidewalk segments by block face and street side (about 1,908 km) plus 510 km of "Not Built" gaps, so presence and absence. Ramsey: 2024-imagery sidewalk polygons countywide (presence only) | St. Paul city; Ramsey County | St. Paul Sidewalks: Public Domain, disclaimer travels with copies. Gaps layer and Ramsey full terms: not read | St. Paul 2023-2024; Ramsey traced 2024, updated 2026 | Verified 2026-11-30 (R3); candidates, not yet in the manifest |
| MnDOT crash data ([MnCMAT2](https://dot.state.mn.us/stateaid/mncmat2.html)) | Pedestrian crashes, 1/1/2016 to 9/30/2026 | Statewide | Tool restricted to traffic safety professionals; public data via [request form](https://www.dot.state.mn.us/trafficeng/safety/crashdata.html) | Annual, after DPS Crash Facts | Verified; public point data is an open question |
| NHTSA FARS | Fatal crashes with location | National | Public domain | Annual | Prior knowledge |
| Skyways (Minneapolis, St. Paul, Duluth, Rochester) | Indoor links and hours | City | Mostly unmapped as open data; OSM has some `highway=footway` + `bridge` | Rare | Gap: likely a project-built dataset |
| Tree canopy (USFS / NLCD canopy, UMN Twin Cities canopy) | Shade and comfort | National 30 m; metro finer | Public domain (federal) | Multi-year | Prior knowledge |
| USGS 3DEP elevation | Slope along routes | National | Public domain | Rolling | Prior knowledge |
| USDA SNAP retailer locations; HRSA health centers; CMS NPPES providers; NCES EDGE school points; MDE school data and attendance boundaries | Ground truth for groceries, clinics, schools | National (MDE: MN) | Public | Quarterly to annual | Prior knowledge |
| City snow-clearing ordinances and plow priority maps | Winter scenario inputs | City | Public records | Seasonal | Gap: research needed |
| UMN Access Across America | Validation of job access | National, block | CC BY-NC 4.0 | Annual | Verified |

**Reproducibility rules.** Every source is fetched by a script, pinned by URL plus date or release ID, checksummed, and recorded in a `data/manifest.yaml`. Raw files are never edited. Large raw data is cached outside git (object storage or DVC); only the manifest is versioned. The Minnesota portal move is the live example of why: URLs that worked a year ago now redirect.

**License watch-outs.** OSM-derived databases must stay ODbL. Combining OSM with Overture places may push the joined output to ODbL as well (OSM Collective Database Guideline). Publishing scores as a *produced work* (tiles, rankings) is usually fine with attribution, but this needs a written decision. CC BY-NC sources (UMN) are for validation only, not redistribution.

**First completeness result (WP0.3, Minneapolis only, 2026-11-29).** OSM shows 91.9% of the city's recorded sidewalk sides, grade A under ADR-0003. Full findings are in the repo at `docs/research/2026-11-29-osm-sidewalk-completeness.md`. Always report the number with these four notes:

- **Measure (ADR-0004, Provisional):** the share of the city's recorded sidewalk sides that OSM shows as `footway=sidewalk` ways.
- **50% rule:** a side counts if at least half of its checks find a sidewalk.
- **Margin:** 1.9 points over the 90% bar. If a side needs a sidewalk at 90% of its checks, the result is 89.7%, not an A. (This check, like the other extra sensitivity checks, was computed for the memo and is not yet rebuilt by the pipeline.)
- **Park Board gap:** Park Board streets reach 43.7%, against 94.5% for city-owned streets.

**Caution on the 95.6% sensitivity figure.** It adds only `highway=footway` ways with no `footway` tag. It does not include cycleways or `highway=path` shared paths, so it does not show the effect of counting them. This matters beside parkways: of the 67 side-km missed on Park Board streets, 50 have a cycleway there. A cycleway may be bike-only, and access tags and imagery were not checked. Untagged footways and shared paths stay out of the headline until WP1.2 decides, after a small sample check, whether they count as walkable.

**Limits of the result.** It covers Minneapolis only and says nothing about OSM completeness elsewhere in Minnesota. It measures whether sidewalk sides are present, matched by count, not width, condition, crossings or accessibility. It relies on a city sidewalk-count field with no published definition.

**Research backlog**

- [ ] Confirm licenses and URLs for each Geospatial Commons dataset on the new portal; count opted-in counties.
- [ ] Ask MnDOT whether geocoded pedestrian crash points can be released for research.
- [ ] Inventory which Minnesota cities publish sidewalk layers; measure OSM sidewalk completeness against them. Minneapolis measured 2026-11-29 (result above). R3 (2026-11-30) found St. Paul and Ramsey County as the next references, and no Met Council or Hennepin-wide sidewalk layer. Still open: which other cities publish a per-street sidewalk count, and the full inventory.
- [ ] Build or source a skyway network with hours (OSM audit, city maps, BOMA guides).
- [ ] Compare grocery sources (OSM, Overture, SNAP list) on a 100-store sample.
- [ ] Check GTFS licenses for every Minnesota agency; find rural and dial-a-ride gaps.
- [ ] **Claude Code** follow-ups from the 2026-11-30 audit: add the R2 and R3 memos to the repo's `docs/research/` (the plan cites both; neither is there); say in the README that "no results yet" means no livability scores yet; fix the README's `tests/` line (the Hopkins test region is not built; tests use a made-up neighbourhood); consider retitling ADR-0003, which defines grades A and B but names only A.

## 6. Scoring method and validation

**\[SPECULATIVE\]** Recommendation: a transparent, absolute (not rank-based) score built from network travel times with a decay function, combined across domains with a geometric-style aggregation so one missing need (no grocery) cannot be fully offset by many cafes. We pick the final method only after the comparison in Phase 2.

**Per-indicator access** for address *i* and destination type *k*, with walk or walk+transit time t to the n-th nearest destination:

```latex
A_{ik} = \sum_{n=1}^{N_k} w_n \, f(t_{ikn}), \qquad f(t) = \begin{cases} 1 & t \le t_0 \\ e^{-\beta (t - t_0)} & t > t_0 \end{cases}
```

**Domain and overall score** (weights p from the persona profile):

```latex
S_i = 100 \cdot \prod_{d} \left( \frac{\epsilon + D_{id}}{1 + \epsilon} \right)^{p_d}, \qquad \sum_d p_d = 1
```

**Method options to compare in Phase 2**

| Option | Pros | Cons |
| --- | --- | --- |
| A. Distance-decay sum, additive (Walk Score style) | Familiar, easy to explain | Cafes can offset a missing grocery; weights arbitrary |
| B. Decay plus geometric aggregation (recommended default) | Penalizes missing essentials; still explainable | Needs a floor (epsilon) to avoid zeros |
| C. Cumulative opportunities at fixed thresholds (15, 30 min) | Very intuitive ("12 groceries in 15 min") | Cliff edges at the threshold |
| D. Rank or quantile index (EPA style) | Robust to units | Relative only; cannot say "good enough" |
| E. Data-driven weights (regress against car-free household share or walk trips) | Grounded in behavior | Circular if outcomes reflect income or housing, not access |

**Validation plan** (no single ground truth exists, so we triangulate):

1. **Behavioral:** correlate with ACS zero-vehicle household share and walk-and-transit commute share by block group, and with walk trip rates from the Metropolitan Council Travel Behavior Inventory, if microdata access allows.
2. **Benchmark:** correlate with Walk Score for a random address sample (within API terms), EPA NWI by block group, and UMN job access by block. Explain the big disagreements, do not hide them.
3. **Ground truth:** field-audit about 50 to 100 addresses across urban, suburban and small-town Minnesota (does the sidewalk exist, is the grocery real, is the crossing safe).
4. **Expert face validity:** a short review by local planners or advocates of the top 20 addresses and bottom-ranked "surprises".
5. **Sensitivity:** rerun with thousands of random weight sets and alternate decay values; publish how often each top address stays in the top 10. That *robustness rank* is part of the headline answer.

**Research backlog**

- [ ] Literature review of decay parameters for walking (by trip purpose and age).
- [ ] Decide whether the score is per address or per household (multi-unit buildings).
- [ ] Request access terms for TBI microdata.
- [ ] Write the pre-registration memo: method chosen before we see the winner, to avoid tuning toward a favorite neighborhood.

## 7. Architecture, compute and state replication

**\[DRAFT\]** One config-driven pipeline, run per state, from raw sources to map tiles, with every stage cached and rerunnable on its own.

**Stages:** ingest (scripts pull pinned sources) → normalize (one schema for addresses, destinations, network) → build networks (walk, wheelchair, winter variants) → classify destinations → compute access → score per persona → aggregate to block, neighborhood, city → export tiles and tables → website.

**Address-scale compute is tractable.** Minnesota has on the order of 2 to 3 million address points (to confirm). The trick is to search from destinations, not from addresses: one multi-source shortest-path run per destination type over the walk graph gives every network node its time to the nearest n destinations, and each address snaps to its node. That is about 40 destination types times a few network variants, minutes each on a laptop with Pandana or a similar library. Transit is the expensive part: compute walk+transit travel-time matrices with Conveyal R5 (via r5py) from small origin cells (H3 or census blocks) at several departure times, then add each address's walk to its cell.

**Proposed stack (to confirm in a spike):**

| Need | Candidate | Why |
| --- | --- | --- |
| Language and data | Python, DuckDB, GeoParquet, GeoPandas | Fast, columnar, reproducible, reads Overture directly |
| Networks | OSMnx or pyrosm, Pandana; OpenSidewalks schema | Proven walk-network tooling |
| Transit routing | r5py (Conveyal R5) | Open, multi-departure-time, used in research |
| Spatial index | H3 | Uniform cells for aggregation and the map |
| Orchestration | Snakemake or Make, one `config/states/<ST>.yaml` per state | Reruns only what changed |
| Data versioning | `data/manifest.yaml` + checksums; DVC or object storage for big files | Git stays small |
| CI | GitHub Actions on a tiny test region (one small city). Live since WP1.1 (16 tests at commit 444bff1); 49 tests pass at main 29b5c9e (2026-11-30). Test region: Hopkins, chosen after WP1.1 (commit e496277), build on hold (ADR-0006 reserved for it); until then tests use a made-up neighbourhood | Every change proves the pipeline still runs |
| Environment | `pyproject.toml` lockfile, Docker image | Same results on any machine |

**State replication design.** A state config names: boundary, OSM extract, GTFS feeds, optional state address and parcel sources, optional sidewalk layers, local destination overrides (for example Minnesota's skyways), and the season scenarios. Each run writes a *data coverage report* (what share of indicators used national fallbacks) so a weaker state is labeled, not silently worse.

**Research backlog**

- [ ] Spike: build the Minneapolis walk graph and time-to-grocery for every address in one day; measure runtime.
- [ ] Spike: r5py for the metro at 3 departure times; measure runtime and memory.
- [ ] Decide address snapping rules (entrance vs parcel centroid; apartment buildings).
- [ ] Pick the second pilot state (a contrast case such as Wisconsin, or a data-rich one such as Massachusetts).

## 8. Interactive product

**\[DRAFT\]** The professional bar is set by three things: a fast vector map that never stalls, an address search that explains its answer, and written "question pages" that guide people through the 50 splits. Recommended stack: MapLibre GL JS with PMTiles on static hosting, plus a data-story framework for the explainers.

**Three surfaces**

1. **The map.** Statewide H3 hexes zoom into address dots. Controls: persona, domain, season (summer and winter), time of day, ability (walk or wheelchair). Hover any place for a score breakdown.
2. **The address report card.** Type an address: total score, domain bars, the nearest grocery, clinic, school and frequent stop with walk times and routes drawn, "what would raise this score", and comparison with the city median.
3. **Question pages.** Scrollable explainers, one per question: "The most car-free address in Minnesota", "Best for families in St. Paul", "Where winter breaks walkability", "Great score, no grocery", "Small towns that beat suburbs". Each page links to the map state that proves it.

**Map stack options**

| Option | Cost | Fit |
| --- | --- | --- |
| MapLibre GL JS + PMTiles (Protomaps basemap) on GitHub Pages or Cloudflare R2 (recommended) | Near zero, no API keys | Open source, fast, fully static, scales to any state |
| deck.gl layered on MapLibre | Free | Best for H3 and route animations; add when needed |
| Mapbox GL + Mapbox Studio | Usage-based fees | Most polished styling tools; vendor lock-in |
| Felt, ArcGIS Online, Kepler.gl | Free tiers | Fast prototyping and sharing; less control for the final product |

**Site framework:** Observable Framework or SvelteKit (both produce static sites, both good for data stories). **Design system:** a small, consistent palette with an accessible color scale (color-blind safe, legible in dark mode), WCAG 2.2 AA, and keyboard navigation, since a wheelchair-user persona on an inaccessible site would undercut the project.

**Research backlog**

- [ ] Collect 10 reference sites to set the quality bar (e.g., NYT and Washington Post interactive maps, Urban Institute data tools, Strava heatmap) and note what makes each feel professional.
- [ ] Prototype tile sizes: statewide address points as PMTiles; check load time on a phone.
- [ ] Decide the address search: our own address index in the browser vs a hosted geocoder.
- [ ] Write the list of 50 questions and rank them by interest and data readiness.

## 9. Phases, work packages and milestones

**\[DRAFT\]** About 40 weeks at roughly 8 to 10 hours a week (confirmed), solo, in six gated phases, with no external deadline. Because it is a portfolio piece, each gate also produces something showable: a write-up, a map screenshot, or a release.

**Roadmap** (six phases, each closed by a gate, over about 40 weeks; the plan doc draws this as a diagram):

| Phase | Weeks | Scope | Gate to leave the phase |
| --- | --- | --- | --- |
| 0. Frame and research (you are here) | 1-4 | Charter, prior work, data audit, indicator cards, method pre-registration | Charter agreed, method pre-registered |
| 1. Minneapolis MVP (first real answer; WP1.1 already done) | 5-10 | 4 domains, 1 persona, every Minneapolis address, internal map | Runs from a clean clone; first top-10 list |
| 2. Method comparison and validation | 11-16 | Compare options A to E, sensitivity runs, benchmarks, field audit | Method frozen, validation memo published |
| 3. Statewide and full framework | 17-26 | All 9 domains, personas, winter and night scenarios, statewide transit | Statewide data release v0.9 with coverage report |
| 4. Product and stories (overlaps Phase 3) | 21-32 | Professional map, address report card, question pages, design review | Usability test with 5 people passes |
| 5. Launch and replicate | 33-40 | v1.0 release with DOI, write-up, second-state pilot from config | End of project |

**Status on 2026-11-30.** Phase 0 is still open. Done: WP0.6 (2026-11-26), WP1.1 (2026-11-29, pulled ahead because it only builds the skeleton) and the OSM completeness analysis part of WP0.3, for Minneapolis only. The repo's `CLAUDE.md` marks WP0.3 done because it tracks only that analysis; this plan's WP0.3 also includes the wider data audit. Open: the rest of WP0.3 (licenses, portal URLs, data register, the city sidewalk-layer inventory), WP0.4 and WP0.5. The Hopkins CI test region was chosen after WP1.1, but its build is on hold. Repo `main` is at 29b5c9e (plan v0.3, PR #2), with CI passing 49 tests.

The Minneapolis MVP comes early on purpose: a rough real answer by week 10 tests the data and the method before we scale anything.

**Work packages** (each becomes a GitHub issue or epic)

| ID | Work package | Phase | Depends on | Output | Where it runs |
| --- | --- | --- | --- | --- | --- |
| WP0.1 | Charter and audience decision | 0 | Your answers | Signed-off section 1 | Here (plan thread) |
| WP0.2 | Prior work deep read | 0 | none | Research memo | Here |
| WP0.6 | Claude Code orientation file and Desktop project folder | 0 | WP0.1 | `CLAUDE.md` + folder skeleton on your computer. Done 2026-11-26 (local only; GitHub came in WP1.1) | **Claude Code** (first session) |
| WP0.3 | Data audit: OSM completeness, licenses, portal URLs | 0 | WP0.6 for the analysis part | Data register at FIRM; sidewalk completeness grades per ADR-0003 and measure per ADR-0004 (Provisional), both building on the R2 memo. Completeness analysis done for Minneapolis 2026-11-29 (91.9%, grade A; the repo marks this part done); licenses, portal URLs and the data register still open | Here for licenses; **Claude Code** for the completeness analysis |
| WP0.4 | Indicator cards for MVP domains | 0 | WP0.3 | 10 to 15 cards | Here |
| WP0.5 | Method pre-registration | 0 | WP0.4 | ADR-0005 (number reserved); also revisits the Provisional ADR-0004 before any ranking is published | Here |
| WP1.1 | Repo, environment, CI, manifest; push to `vjrupp49` | 1 | WP0.6 | Running skeleton. Done 2026-11-29: public repo, WP1.1 commit 444bff1 with CI passing 16 tests. Later on `main`: decisions commit e496277 (PR #1, 49 tests), plan v0.3 at 29b5c9e (PR #2) | **Claude Code** |
| WP1.2 | Walk network and address snapping, Minneapolis | 1 | WP1.1 | Graph + tests; decides whether untagged footways and shared paths count as walkable, after a small sample check | **Claude Code** |
| WP1.3 | Destinations: grocery, pharmacy, clinic, school, frequent transit | 1 | WP0.4 | Clean destination tables | **Claude Code** |
| WP1.4 | Access and score for 1 persona | 1 | WP1.2, WP1.3 | Address scores | **Claude Code** |
| WP1.5 | Internal map and first top-10 | 1 | WP1.4 | MVP review | **Claude Code**, review here |
| WP2.1 | Method options A to E implemented | 2 | WP1.4 | Comparison notebook | **Claude Code** |
| WP2.2 | Validation and sensitivity | 2 | WP2.1 | Validation memo | **Claude Code**, memo here |
| WP2.3 | Field audit of about 50 addresses | 2 | WP1.5 | Audit dataset | You, on foot |
| WP3.1 | Remaining domains (safety, comfort, leisure, education) | 3 | WP2.2 | Indicators live | **Claude Code** |
| WP3.2 | Transit routing statewide (r5py) | 3 | WP1.1 | Travel-time matrices | **Claude Code** |
| WP3.3 | Winter network: skyways, snow policy | 3 | WP0.3 | Winter scenario | Research here, build in **Claude Code** |
| WP3.4 | Personas and scenario runs | 3 | WP3.1 | Persona scores | **Claude Code** |
| WP3.5 | Statewide run and coverage report | 3 | all WP3 | Data release v0.9 | **Claude Code** |
| WP4.1 | Design system and map prototype | 4 | WP1.5 | Clickable prototype | **Claude Code** |
| WP4.2 | Address report card | 4 | WP3.4 | Feature | **Claude Code** |
| WP4.3 | Question pages (first 10) | 4 | WP3.5 | Stories | Writing here, build in **Claude Code** |
| WP4.4 | Accessibility and usability testing | 4 | WP4.1 to WP4.3 | Test report | You, with 5 testers |
| WP5.1 | Methods write-up, README, DOI | 5 | WP2.2 | v1.0 release | Here + **Claude Code** |
| WP5.2 | Second-state pilot | 5 | WP3.5 | Replication report | **Claude Code** |
| WP5.3 | Outreach: planners, U of M, local press | 5 | WP5.1 | Launch | You |

**When Claude Code comes in.** Everything in Phase 0 except the OSM completeness analysis happens in this planning project. Claude Code on your computer starts at WP0.6: you hand it the orientation file, and it creates the project folder on your Desktop with the repo layout from section 10; connecting it to GitHub happened in WP1.1. From Phase 1 on, almost all building happens in Claude Code, and planning, research memos and reviews stay here. The orientation file is kept in the repo as `CLAUDE.md` and updated at each gate so every Claude Code session knows the current phase, decisions and rules. WP0.6 was completed on 2026-11-26: local repo with the folder layout, config and manifest skeletons, templates, ADR-0001 (initial decisions) and ADR-0002 (MIT code license), and a data cache at C:\\Users\\vjrup\\mcfl-data. WP1.1 followed on 2026-11-29: the repo is public at github.com/vjrupp49/minnesota-car-free-living (WP1.1 commit 444bff1, 16 tests). Later commits brought `main` to 29b5c9e (PR #2), where CI passes 49 tests. The Python environment moved out of OneDrive; it has been checked inside the Claude desktop app but not yet in Vincent's own terminal.

## 10. Repository layout and GitHub presentation

**\[DRAFT\]** One public monorepo holds the plan, the method, the pipeline and the site, so a reader can go from a map dot to the exact code that produced it.

```
minnesota-car-free-living/       # github.com/vjrupp49/minnesota-car-free-living
  README.md                      # headline finding, map link, 60-second method, how to run
  docs/
    plan/PROJECT_PLAN.md         # this document, exported
    decisions/0001-*.md          # one ADR per decision
    research/                    # one memo per research sprint
    indicators/                  # one card per indicator
    method/                      # the published methodology
  config/
    states/MN.yaml               # sources, scenarios, overrides per state
    personas.yaml                # weighting profiles
  data/
    manifest.yaml                # pinned sources, checksums, licenses
    raw/ interim/ processed/     # git-ignored; rebuilt by pipeline
  pipeline/                      # ingest, normalize, network, access, score, aggregate, export
  tests/                         # unit tests; tiny test region (Hopkins) once built
  web/                           # map and question pages
  notebooks/                     # exploration only, never a pipeline step
  .github/                       # CI, issue templates (board automation not set up)
  CITATION.cff  LICENSE  DATA_LICENSE.md  CONTRIBUTING.md  CHANGELOG.md
```

**Project management on GitHub.** Milestones mirror the phases in section 9. Each work package is an issue; research sprints use a "Research" issue template (question, sources, output memo, decision needed). A GitHub Projects board is planned to track status (not set up yet). Releases are tagged (v0.1 data release, v1.0 public launch) with a Zenodo DOI so the work is citable.

**Licensing.** Code under MIT (ADR-0002); derived data under ODbL where OSM-derived, otherwise CC BY 4.0. Spelled out in `DATA_LICENSE.md`.

**What makes it look professional on GitHub:** a README that opens with the answer and a map image, a clean one-command reproduce path (`make all STATE=MN`), CI badges, a methods page written for non-experts, and a citation file.

## 11. Risks, assumptions, questions and logs

### Risk register

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| OSM sidewalks and amenities are incomplete outside Minneapolis and St. Paul, biasing scores toward mapped places | High | High | Measure completeness against city layers; use Overture and federal lists as cross-checks; publish a confidence layer. First measurement done, for Minneapolis only (2026-11-29): 91.9%, grade A, but Park Board streets reach only 43.7% (section 5). St. Paul and Ramsey County are the next references (R3) |
| The "winner" flips under small method changes, weakening the headline | High | Medium | Make robustness rank part of the headline; pre-register the method |
| License conflicts (ODbL share-alike, CC BY-NC) block redistribution | Medium | High | License review before Phase 3; keep NC sources for validation only |
| Scope creep: 9 domains times 7 personas times seasons | High | High | MVP is 4 domains, 1 persona, Minneapolis; everything else is a later milestone |
| Transit routing at state scale is slow or costly | Medium | Medium | Coarser origin cells; compute only where GTFS exists |
| Skyway and snow data must be built by hand | High | Medium | Treat as a contained sub-project with its own milestone |
| Source URLs move (already happening with the MN portal) | High | Low | Manifest with archived copies and checksums |
| Publishing address-level scores invites misuse (real estate marketing, stigma) | Medium | Medium | Ethics note; show addresses as points without owner data; aggregate where small populations |
| Solo-project burnout over a long timeline | Medium | High | Short milestones with something publishable at each one |

### Assumptions

- Residential addresses are the origin set (not every parcel or workplace).
- Walking speed 1.2 m/s default, slower for older-adult and wheelchair personas (to research).
- Near-zero budget (confirmed): free, open-source tools; GitHub Pages hosting; Cloudflare R2's free tier only if map tiles outgrow Pages; no paid data or APIs.
- Solo project (confirmed): Vincent leads, Claude supports research and engineering. Field audit sized to about 50 addresses.

### Open questions for Vincent

- [ ] Should the default persona be "car-free adult", or should there be no default?
- [ ] Is a write-up beyond the README a goal (a blog post or case study for the portfolio)?
- [ ] Sidewalk completeness: confirm how `sidewalk=yes` counts. ADR-0004 (Provisional) says it names no side, so it can establish one side only. This affects level 2 (street tags) only, not the headline, and is listed as not separately approved. Revisit with ADR-0004 at WP0.5. (The 90% grade A bar was settled 2026-11-29 in ADR-0003.)
- [ ] Which other Minnesota cities publish a per-street sidewalk count, and which publish sidewalk layers at all? Partly answered by R3 (2026-11-30): St. Paul is the next test city (Public Domain, per street side, with a gaps layer for absence), and Ramsey County's 2024 polygons are the suburban check. No per-street count was found outside Minneapolis; the full inventory is still open.
- [ ] Should we email city and county GIS offices to confirm licenses before reusing their layers beyond validation (R3 step 3)? It is outward-facing, so it is your call.
- [ ] Check the Python environment in your own terminal: it moved out of OneDrive and has only been checked inside the Claude desktop app.

Answered 2026-11-25: audience is Vincent's own portfolio (passion project); 8 to 10 hours a week is fine; solo; very small budget; name *Minnesota Car Free Living* on the `vjrupp49` GitHub account.

Closed 2026-11-30: git commits use Vincent's personal Gmail address (repo and global Git settings); a GitHub noreply address is not configured. Trade-off: that address is public in all 11 commits on `main`. Switching to the noreply address would hide it only in new commits; removing it from existing ones would need a history rewrite.

### Questions a reviewer will ask (and where we answer them)

- Why should I trust your weights? (section 6, sensitivity and validation)
- Does a high score just mean expensive? (context layers, equity question RQ5)
- How do you handle apartment buildings with hundreds of units at one address? (backlog, section 6)
- Is a gas station a grocery store? (indicator cards)
- What about winter, night, and disability? (domains F and H, personas)
- Are small towns treated fairly against Minneapolis? (data coverage report)
- Can I reproduce your top-10 list? (one-command pipeline)
- How old is the data, and when will it update? (manifest; annual refresh plan)
- How do you differ from Walk Score, and did you check against it? (sections 2, 3, 6)
- Could this be used to justify cutting service in low-scoring areas? (ethics note)

### Decision log

| Date | Decision | Reason | Status |
| --- | --- | --- | --- |
| 2026-11-25 | Name *Minnesota Car Free Living*; public repo on `vjrupp49` | Vincent's choice | Decided |
| 2026-11-25 | Audience is a portfolio: optimize for a clear story, polish and a reproducible repo, not peer review | Vincent's answer | Decided |
| 2026-11-25 | Near-zero budget: GitHub Pages + PMTiles, no Mapbox or paid APIs | Vincent's answer; the open stack already fits | Decided |
| 2026-11-25 | Solo pace of 8 to 10 hours a week, about 40 weeks, no deadline | Vincent's answer | Decided |
| 2026-11-25 | Walkability is defined as car-free livability (walk, transit, rolling) | Your framing; matches the project name | Proposed |
| 2026-11-25 | National-first data with state upgrades | Needed for replication across states | Proposed |
| 2026-11-25 | Method chosen and pre-registered before rankings are viewed | Credibility of the headline answer | Proposed |
| 2026-11-27 | Sidewalk completeness = share of street side-length whose sidewalk status OSM states (tags or drawn sidewalk); grade A at 90% or more | R2 memo; needed for WP0.3; becomes ADR-0003 | Superseded 2026-11-30: only the 90% grade A bar was adopted (ADR-0003); the measure is ADR-0004 (see the 2026-11-30 row) |
| 2026-11-27 | GitHub connection moved from WP0.6 to WP1.1 | WP0.6 stayed local; commit email still to choose (reason corrected 2026-11-30) | Decided; pushed in WP1.1 on 2026-11-29 |
| 2026-11-29 | ADR-0003: grade A is 90% or more, including exactly 90%; B is 75% to under 90%; no other grades defined yet | Vincent delegated the bar (90%, not 85%); recorded in the repo | Decided |
| 2026-11-29 | ADR-0004: the Minneapolis measure is the share of recorded sidewalk sides that OSM shows as footway=sidewalk ways, with a side counted if at least half its checks find a sidewalk; it lists the build choices not separately approved | Revisit at WP0.5 pre-registration, before any ranking is published | Provisional |
| 2026-11-29 | Minneapolis result accepted: 91.9%, grade A, always reported with the measure, the 50% rule, the 1.9-point margin (89.7% under a 90% rule) and the Park Board gap (43.7% vs 94.5%) | WP0.3 findings in the repo | Decided |
| 2026-11-29 | Untagged footways and shared paths stay out of the headline; WP1.2 decides after a small sample check | The 95.6% sensitivity run excludes cycleways and shared paths | Decided |
| 2026-11-29 | ADR numbers reserved: 0005 for method pre-registration, 0006 for the Hopkins test region (written when built) | Keeps ADR numbering stable | Decided |
| 2026-11-29 | CI test region is Hopkins; its build is on hold | Recorded in the repo after WP1.1, in commit e496277 (corrected 2026-11-30) | Decided |
| 2026-11-30 | St. Paul is the next completeness test city; Ramsey County polygons for the suburbs | R3 memo: the only other per-side reference with presence and absence | Proposed |
| 2026-11-30 | Correction to the 2026-11-27 row: ADR-0003 sets only the grades (A at 90% or more, B 75% to under 90%) and defers the measure. ADR-0004 defines it: sum(min(OSM sides, city sides) × length) / sum(city sides × length), headline counting only `footway=sidewalk` ways, a side counted if at least half its checks find a sidewalk. Street tags (`sidewalk=*`) enter only at level 2 | Plan audit against the repo; the R2 "stated status" measure was not adopted | Provisional (ADR-0004) |
| 2026-11-30 | Git commits use Vincent's personal Gmail; no GitHub noreply address | Already used for all 11 commits on `main`; the address is public in history | Decided |

### Research backlog index

Each section above ends with its own backlog. Priority order for the first sprints: (1) OSM completeness in Minnesota, (2) grocery definition, (3) decay parameters, (4) license review, (5) skyway and winter data, (6) transit compute spike.

### Changelog

| Date | Version | Change |
| --- | --- | --- |
| 2026-11-30 | v0.4 | Aligned with the repo (main 29b5c9e, CI 49 tests): completeness measure attributed to ADR-0004, with the 2026-11-27 decision marked superseded and a correction row added; `sidewalk=yes` question restated per ADR-0004; commit email question closed (personal Gmail, public in history); WP0.6 date 2026-11-26; WP1.1 commit 444bff1 (16 tests) vs later e496277 and 29b5c9e; Hopkins dated to e496277; GitHub push placed in WP1.1; WP0.3 status clarified; "no livability scores yet"; one-command reproducibility marked as a target (89.7% not rebuilt by the pipeline); board automation marked not set up; Claude Code follow-up added (R2 and R3 memos missing from `docs/research/`) |
| 2026-11-29 | v0.3 | WP1.1 done (public repo, CI 49 tests, main e496277); WP0.3 completeness analysis done for Minneapolis (91.9%, grade A), with its reporting notes, sensitivity caution and limits in section 5; ADR-0003 to 0006 logged; section 5 Minneapolis licenses (CC0) and layers updated, St. Paul and Ramsey added from R3; top risk updated; roadmap status line and work-package statuses; open questions updated |
| 2026-11-27 | v0.2.1 | WP0.6 done; GitHub connection deferred to WP1.1; WP0.3 output points to the R2 sidewalk completeness memo (ADR-0003); open questions on commit email and the grade A threshold; roadmap given as text in the Markdown export |
| 2026-11-25 | v0.2 | Added project identity (name, GitHub, portfolio audience, near-zero budget, solo); roadmap moved to DRAFT; decisions logged; open questions updated. Then: "Where it runs" column marking Claude Code steps; new WP0.6 Claude Code orientation file and Desktop folder |
| 2026-11-25 | v0.1 | First draft: prior work review, data register, indicator framework, method options, architecture, product, phases, risks |

## Sources

Pages opened 2026-11-25:

- [Walk Score methodology](https://www.walkscore.com/methodology.shtml)
- [EPA National Walkability Index user guide and methodology](https://www.epa.gov/smartgrowth/national-walkability-index-user-guide-and-methodology) and its [June 2021 PDF](https://www.epa.gov/sites/default/files/2021-06/documents/national_walkability_index_methodology_and_user_guide_june2021.pdf)
- [UMN Access Across America: Walk 2024 Data](https://conservancy.umn.edu/items/1dfb9387-40e3-4bdb-981e-009144c533ff), [CTS news, January 2026](https://www.cts.umn.edu/news-pubs/news/2026/january/access), [Accessibility Observatory](https://www.cts.umn.edu/programs/ao)
- [Bruno et al., A universal framework for inclusive 15-minute cities (arXiv 2408.03794)](https://arxiv.org/html/2408.03794v1)
- [OpenSidewalks, University of Washington](https://sidewalks.washington.edu/about)
- [Overture places guide](https://docs.overturemaps.org/guides/places/), [addresses guide](https://docs.overturemaps.org/guides/addresses/), [FAQ](https://overturemaps.org/about/faq/), [attribution](https://docs.overturemaps.org/attribution/)
- [MnDOT crash data](https://www.dot.state.mn.us/trafficeng/safety/crashdata.html), [MnCMAT2](https://dot.state.mn.us/stateaid/mncmat2.html)
- [Minneapolis open data](https://www.minneapolismn.gov/government/government-data/open-data/)
- [MNIT: Modernization of the Geospatial Commons Platform](https://mn.gov/mnit/about-mnit/tmf/modernization-of-the-geospatial-commons-platform.jsp)
- [Metropolitan Council Regional Pedestrian Safety Action Plan](https://metrocouncil.org/Transportation/System/Bicycle-and-Pedestrian/Studies/Regional-Pedestrian-Safety-Action-Plan/Regional-Pedestrian-Safety-Action-Plan.aspx) (listed, not yet read in full)
- [Frank et al., The development of a walkability index (BJSM 2010)](https://atl.sites.olt.ubc.ca/files/2011/06/developing-a-walkability-index.pdf) (listed, not yet read in full)
