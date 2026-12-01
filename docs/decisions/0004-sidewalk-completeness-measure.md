# ADR-0004: How OSM sidewalk completeness is measured

- **Status:** Provisional
- **Date:** 2026-11-29

> **Provisional.** The measure is in use, and its Minneapolis result is accepted as the WP0.3 result.
> It will be revisited at WP0.5 pre-registration, before any ranking is published. The
> [implementation choices](#implementation-choices-made-while-building) listed below were not
> separately approved.

## Context
The plan asks how complete OpenStreetMap (OSM) sidewalk mapping is compared with city sidewalk layers
(section 5) but does not define "complete". Minneapolis publishes two relevant layers, and neither is
a set of sidewalk centerlines:

- street centerlines with a sidewalk count per segment (0, 1 or 2; the field is not documented);
- sidewalk edge lines traced from aerial photos; about three quarters of the records used have
  source dates from 1989 to 1991.

The project owner approved the approach below on 2026-11-29.

## Decision
**Headline: street sides.** Of the sidewalk sides the city records, the share OSM shows:
`sum(min(OSM sides, city sides) × length) / sum(city sides × length)`.

- Check both sides about every 10 m, skipping 15 m at each end of a segment.
- Look up to 25 m to each side; also report 20 and 30 m.
- A side counts if at least half of its checks find a sidewalk.
- Leave out interstates, ramps, nonexistent roads and blank counts, and report how many.
- Also report exact agreement, streets where OSM shows more sides, partial gaps, results by road
  owner, and a map-ready table by segment.

**Cross-check: edge matching.** The share of the length of public and boulevard sidewalk edges that has
an OSM sidewalk within 5 m; also report 3 and 8 m.

**What counts as an OSM sidewalk**, at three levels:
1. (headline) separately drawn ways tagged `footway=sidewalk`;
2. level 1 plus `sidewalk=*` tags on streets;
3. level 1 plus nearby `highway=footway` ways that have no `footway` tag.

Grades (ADR-0003) are applied to the headline number only.

**Untagged footways and shared paths stay out of the headline.** Level 3 is reported only as a
sensitivity figure (Minneapolis: 95.6% overall). It adds `highway=footway` ways that have no
`footway` tag, and nothing else: cycleways and `highway=path` shared paths are not counted at any of
the three levels, so 95.6% does not show what counting them would do. Whether untagged footways and
shared paths count as walkable is decided in WP1.2, after a small sample check.

The settings live in `config/sidewalk_completeness.yaml`.

### Implementation choices made while building
These were not part of the approval, so the owner may want to change them:
- At level 2, a street's tags are read from OSM streets within 15 m of a check and within 30° of the
  city segment's direction. `sidewalk=yes` names no side, so it can establish one side only.
  `sidewalk=separate` adds nothing, because the drawn sidewalk is already counted at level 1.
- Level 3 does not include the street tags of level 2.
- A segment of 30 m or less gets a single check at its middle.
- A segment is in the city if its midpoint is inside the boundary or within 30 m of it.
- Streets with a partial sidewalk gap are included in the headline and also reported on their own.

Added on 2026-11-29 from a re-read of the code, also not separately approved:

- Level 2 reads tags only from these OSM `highway` classes: trunk, primary, secondary and tertiary
  (and their links), unclassified, residential, living_street, service, road and busway.
- The values that count are `sidewalk=yes`, `both`, `left` or `right`, and `sidewalk:both`,
  `sidewalk:left` or `sidewalk:right` set to `yes`.
- A segment drawn in several parts has each part trimmed and checked separately, and the checks are
  pooled.
- A segment with an unexpected sidewalk count (not 0, 1 or 2) or no geometry is left out and
  reported.
- The edge cross-check cuts edges into 2 m pieces and keeps the pieces whose midpoint is inside the
  boundary, without the 30 m tolerance used for streets.

Added on 2026-11-30 for St. Paul, also not separately approved. St. Paul publishes sidewalk lines by
block face and street side, but no per-street sidewalk count, which the Consequences below say the
headline needs. The owner chose the following in reply to a question, before any St. Paul figure
was computed. They are not part of the approval of this ADR and are open at WP0.5 with the rest:
- **Derived city sides.** On each street segment the city's sides are derived from its sidewalk lines
  with the same checks as OSM (every 10 m, 15 m trimmed at each end, 25 m reach, a side counts if at
  least half of the checks find a line; 20 and 30 m vary the city's sides and OSM together). The
  headline formula and the grade are then applied as for Minneapolis. A St. Paul figure is always
  reported as "city sides derived from the city's sidewalk lines", and is not like-for-like with
  Minneapolis, whose city count is recorded.
- **Street reference.** The city's "Streets Unformatted" centerlines (all route systems, so trunk
  highways are included). Left out and reported: interstates (route code 01, read from street
  names; the codes are not documented), streets with status Retired or Out of Service, streets named
  as ramps (`<street> TO <street>`) and streets named as alleys. Blank status stays in.
- **Which sidewalk lines count.** All Sidewalks records, whatever their `SIDE` label, owner or bridge
  flag (all have status Active). Owner is the street layer's owner.
- **"Not Built" gaps.** Only the Sidewalks lines define city sides, so the gaps layer does not change
  the headline. It is reported as a check only: how much gap length has an OSM sidewalk nearby, and
  how much has a recorded sidewalk line nearby. The gaps are a 2023-04-28 snapshot without street
  or side.
- **Not run for St. Paul:** the edge cross-check (no edge layer) and the partial-gap breakdown (no
  flag). The same derivation applied to Minneapolis edge lines is reported as a calibration, not a
  headline.

## Consequences
- The headline measures sides present, not sidewalk length, width, condition, crossings or
  accessibility.
- It rests on a city field with no published definition.
- It needs a city layer with a per-street sidewalk count. A city that publishes only geometry can use
  the edge or line cross-check, whose numbers are not comparable with the headline.
- Open until WP0.5: whether this measure and the choices above stand.

## Alternatives considered
- **Edge matching as the headline:** older reference data, two edges per sidewalk, and sensitive to the
  match distance. Kept as the cross-check.
- **Length ratio by grid cell:** extra paths in one place can hide missing sidewalks in another.
