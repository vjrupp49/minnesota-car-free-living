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
