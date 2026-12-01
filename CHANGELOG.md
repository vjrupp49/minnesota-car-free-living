# Changelog

Changes a reader of this repository would notice.

## Unreleased

### Added
- 2026-11-26: Project skeleton (WP0.6): folder layout, living plan v0.2, config and data manifest
  skeletons, ADR-0001, document templates and issue templates.
- 2026-11-27: MIT license for the code (ADR-0002).
- 2026-11-29: Sidewalk completeness grade A threshold set at 90% (ADR-0003).
- 2026-11-29: Python 3.12 environment locked with uv, a data manifest check, tests and CI (WP1.1).
- 2026-11-29: OSM sidewalk completeness for Minneapolis (WP0.3): scripts that fetch four pinned
  sources into the data manifest, the analysis and its tests, ADR-0004 (the measure) and a research
  memo. Result: 91.9%, grade A. Measure (ADR-0004): the share of the sidewalk sides the city records
  that OSM shows as `footway=sidewalk` ways. A side counts if at least 50% of its checks find a
  sidewalk. The margin over the 90% bar is 1.9 points. Park Board streets score 43.7%, city-owned
  streets 94.5%.
- 2026-12-01: OSM sidewalk completeness for St. Paul (WP0.3 follow-up): the City's Sidewalks and
  Sidewalk Gaps layers and its street centerlines are fetched into the data manifest, and the
  analysis runs for St. Paul. St. Paul records no sidewalk count per street, so its sides are
  derived from the City's sidewalk lines. Result, proposed and not yet accepted: **89.4%, grade B**
  on the ADR-0004 measure with derived city sides (50% rule), 0.58 points under the 90% bar for
  grade A; not like-for-like with Minneapolis. Sensitivity: 89.4% with street tags, 93.2% with
  untagged footways (no grade). The Sidewalks layer is public domain with a disclaimer that travels
  with copies; the Gaps and street layers state no license (`UNVERIFIED`). Memo:
  `docs/research/2026-12-01-st-paul-sidewalk-completeness.md`.
- 2026-12-01: Sensitivity checks for the St. Paul figure (WP0.3 follow-up): `pipeline.sidewalks.sensitivity`
  repeats the headline with the 90%-of-checks side rule (the one-off Minneapolis check, now
  reproducible: 89.7%) and with each route or status exclusion rule switched off, at three reach
  distances, for both cities. St. Paul, still proposed and not accepted: grade B at the approved 25 m
  reach in all 18 variants (86.1% to 90.0%). Across all 54 variants, including the 20 and 30 m
  reach, it ranges from 86.1% to 90.5% and six variants reach A (the 90% rule applied to OSM and
  derived city sides together, at 20 m). With the 90% rule on OSM sides only, Minneapolis is 89.7%
  and St. Paul 86.5%. Headlines and settings are unchanged (91.9% A, 89.4% B). Memo:
  `docs/research/2026-12-01-st-paul-sensitivity-checks.md`. Totals only; no segment results.

### Changed
- 2026-11-29: Accepted that result for WP0.3.
- 2026-11-29: ADR-0003: exactly 90% earns grade A; grade B is 75% to under 90%; under 75% has no
  grade. The analysis assigns grades this way, and its `results.json` headline now carries the side
  rule, the margin and coverage by road owner.
- 2026-11-29: ADR-0004 is now Provisional, to be revisited at WP0.5 pre-registration before any
  ranking is published. It lists the implementation choices that were not separately approved.
- 2026-11-29: Untagged footways stay out of the headline and are a sensitivity figure only (95.6%
  overall). That figure does not include cycleways or `highway=path` shared paths. Whether untagged
  footways and shared paths count as walkable is decided in WP1.2 after a small sample check.
- 2026-11-29: The Python environment can live outside the project through a `.venv` redirect file,
  to keep it out of cloud-synced folders (see CONTRIBUTING.md).
- 2026-11-30: The living plan is now v0.3 (it replaces v0.2), copied unchanged from the planning
  project's export. It adds the Minneapolis result with its reporting notes and limits, St. Paul and
  Ramsey County as candidate sidewalk sources, and new decision log entries and open questions. Some
  of its statements do not yet match the repository's records and are to be reconciled in the
  planning project.
- 2026-11-30: The living plan is now v0.4 (it replaces v0.3), copied unchanged from the planning
  project's export.
- 2026-11-30: Added the research memos R1 (OSM completeness in Minnesota), R2 (sidewalk completeness
  definition) and R3 (sidewalk ground truth) to `docs/research/`. Their text is unchanged; the files
  are renamed to the dated naming pattern and R2's link to R1 points to the new name. R2 is an earlier
  proposal: for the grades and measure in use, see ADR-0003 and ADR-0004.
- 2026-12-01: ADR-0004 lists the St. Paul choices (derived city sides, street reference, exclusions,
  treatment of Not Built gaps) as not separately approved. Its measure, thresholds and status are
  unchanged. The Minneapolis result is unchanged at 91.9%, grade A. The analysis also reports the
  derived-sides method applied to Minneapolis (94.4%) as a calibration, not a headline.
- 2026-11-30: The README now says there are no livability scores yet, and that tests use a made-up
  neighbourhood until the Hopkins test region is built.
