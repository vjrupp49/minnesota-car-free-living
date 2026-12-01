# St. Paul sidewalk completeness: sensitivity checks

Work package: WP0.3 follow-up. Measure: [ADR-0004](../decisions/0004-sidewalk-completeness-measure.md).
Grade thresholds: [ADR-0003](../decisions/0003-sidewalk-completeness-grade-a.md). Builds on
[the St. Paul memo](2026-12-01-st-paul-sidewalk-completeness.md) and
[the Minneapolis memo](2026-11-29-osm-sidewalk-completeness.md).

## Result
**The St. Paul figure is still proposed, not accepted: 89.4%, grade B** (the city's sides derived, 50%
rule, 25 m reach; 0.58 points under the 90% bar). Nothing here changes it, any threshold, the measure
or an ADR.

- **At the approved 25 m reach, grade B holds in all 18 variants tried.** The range is **86.1% to
  90.0%**. The closest to the bar is 89.998%, 0.002 points under it.
- **Across every variant, including the earlier 20 and 30 m reach results, grade B does not hold in
  all of them.** The range is 86.1% to 90.5%, and 6 of the 54 variants reach A. All six are one
  reading at a 20 m reach (the 90% rule applied to OSM sides and to the derived city sides together),
  at 90.35% to 90.45%.
- **Switching an exclusion rule off never moves the figure up by more than 0.001 points** (alley) and
  lowers it by up to 0.8 points (all four off). The exclusion rules are not what holds the grade at B.
- **The 90%-of-checks rule, like for like with Minneapolis** (OSM sides only): St. Paul 86.5% (grade
  B), Minneapolis 89.7% (grade B). The pipeline reproduces the earlier one-off Minneapolis figure of
  89.7%.

## Question
How firm is the St. Paul grade (89.4%, B, 0.58 points under the bar) when the one-off checks made for
Minneapolis are repeated, and when each exclusion rule is switched off?

## Sources
No new data: the raw files of the earlier memos, checked against `data/manifest.yaml` (retrieved
2026-12-01 for St. Paul, 2026-11-29 for Minneapolis). The results are in
`<data_root>/processed/sidewalk_completeness_sensitivity/<area>/results.json`, totals only.

To rebuild (each takes about 3.5 minutes):

```
uv run python -m pipeline.sidewalks.sensitivity --state MN --area st_paul
uv run python -m pipeline.sidewalks.sensitivity --state MN --area minneapolis
```

## How the variants are made
`pipeline/sidewalks/sensitivity.py` scores every street segment once, with all the route-type and
status exclusion rules switched off. Each variant then keeps the segments whose matching rules are
all off, and counts sides from the stored checks, so each number equals a full rerun with that setting
(a test compares them). A street whose rule is off is scored like any other street: its city sides
are derived from the city's lines (St. Paul) or taken from the recorded count (Minneapolis), and its
OSM sides are found with the same checks. The headline code and `config/sidewalk_completeness.yaml`
are unchanged. After the change a full rerun gives 91.9337895% (Minneapolis, A) and 89.4206533%
(St. Paul, B), and both results files are identical to before.

Rules about the boundary ("outside the boundary": 8 St. Paul segments, 2.7 km) and missing geometry
(1 segment) are structural and are not varied.

## Findings

### 1. The 90%-of-checks requirement, both cities
A side counts only if at least 90% of its checks find a sidewalk (50% in the headline). 25 m reach, all
exclusion rules on. The margin is to the 90% bar for grade A, unrounded.

| Reading | What the 90% applies to | Minneapolis | St. Paul |
| --- | --- | --- | --- |
| Headline (50% rule) | everything at 50% | 91.934% (A, +1.934) | 89.421% (B, -0.579) |
| **90%, OSM sides only** | OSM sides. City sides: recorded count (Minneapolis); derived at 50% (St. Paul) | **89.703% (B, -0.297)** | **86.489% (B, -3.511)** |
| 90%, OSM and derived city sides | OSM sides and derived city sides. Minneapolis: derived from its edge lines (a calibration, not its headline) | 94.697% (A, +4.697) | 89.998% (B, -0.002) |

- **Minneapolis reproduces the earlier 89.7%** (89.703%), so that one-off check can now be repeated.
  Under the 90% rule the Minneapolis grade drops to B, as the first memo reported.
- **Like for like (row 2), St. Paul falls 2.9 points and Minneapolis 2.2.** St. Paul's OSM sidewalks
  are less often drawn along most of a block.
- **Row 3 is not like for like.** Requiring 90% of the checks for the derived city sides as well drops
  the city sides that are only partly covered by city lines (St. Paul city side-km 2,057 against
  2,168), and OSM covers a larger share of what is left: +0.58 points in St. Paul, +2.76 in Minneapolis
  (whose sides there come from edge lines). In St. Paul it lands 0.002 points under the bar, so a
  small change of reach tips it. We do not recommend quoting it.

### 2. Each exclusion rule, on and off (St. Paul, 50% rule, 25 m)
"Affected" is the segments inside the boundary that the rule leaves out. Side-km are the city's
derived sides on them. "OSM covers" is level 1 coverage on them when they are scored.

| Rule | Affected segments | Street km | City side-km | OSM covers | Headline with the rule off | Margin to 90% |
| --- | --- | --- | --- | --- | --- | --- |
| **All four on (baseline)** | | | | | **89.421%** | -0.579 |
| Interstate (route code `01`) | 311 | 57.0 | 2.4 | 30.5% | 89.354% | -0.646 |
| Retired or out of service | 177 (175 this rule only) | 13.3 | 11.5 | 79.2% | 89.367% | -0.633 |
| Ramp (name "... TO ...") | 409 (405 this rule only) | 64.5 | 8.2 | 63.8% | 89.324% | -0.676 |
| Alley (name) | 28 (26 this rule only) | 3.4 | 0.1 | 100% | 89.421% (+0.0006) | -0.579 |
| All four off | 921 | 137.9 | 22.3 | 68.4% | 89.206% | -0.794 |

The counts differ slightly from the earlier memo's left-out list (311, 177, 408, 26) because that list
gave each segment to the first rule that matched; here a segment is counted under every rule that
matches it. The streets the rules remove are on average worse mapped than the city as a whole (except
alleys, which are tiny), so keeping them in lowers the figure, a little. Under the 90% rule (OSM sides
only) the same switches give 86.1% to 86.5%.

For Minneapolis (not requested; its interstate, ramp and "nonexistent" street types) the rules move the
headline by at most 0.013 points (91.934% to 91.921%); the interstate and nonexistent streets have no
city side.

### 3. Combined range
All variants: the three side-rule readings above, by the six exclusion settings (baseline, four rules
off alone, all off), by three reach distances (20, 25 and 30 m) = 54 variants for St. Paul. This
**includes the earlier 20 and 30 m reach results.** Level 1 only (levels 2 and 3 are not graded).

| Reach | 50% rule, six exclusion settings | 90%, OSM sides only | 90%, OSM and city sides |
| --- | --- | --- | --- |
| 20 m | 89.69% to 89.85% (B) | 86.67% to 86.89% (B) | **90.35% to 90.45% (A)** |
| **25 m** | 89.21% to 89.42% (B) | 86.09% to 86.49% (B) | 89.85% to 90.00% (B) |
| 30 m | 89.04% to 89.29% (B) | 86.06% to 86.59% (B) | 89.68% to 89.85% (B) |

- **Lowest:** 86.06% (30 m, 90% for OSM sides only, all four rules off).
- **Highest:** 90.45% (20 m, 90% for OSM and city sides; 90.4531% with the alley rule off).
- **At 25 m only (18 variants): 86.09% to 89.998%, all grade B.**
- **Grade B does not hold in all 54.** It flips to A in six: the 90%-for-both reading at 20 m, with all
  rules on (90.452%, +0.452) and with each rule off alone or all off (+0.350 to +0.453). No variant
  with the 50% rule, or with the 90% rule on OSM sides only, reaches A at any reach.

Minneapolis for comparison (45 variants): the 50% rule is A at every reach and exclusion setting
(91.66% to 92.17%). With the 90% rule on OSM sides only it is B at 20 and 25 m (89.24%, 89.70%) and
**A at 30 m (90.19%)**, so Minneapolis's own grade is not firm under that rule either. Its headline
stays 91.9%, grade A.

## Limits
- The 90% rule is a stress test, not a candidate measure: a side then counts only when nearly the whole
  block face is mapped, so it measures completeness of block faces more than presence of a sidewalk.
- The exclusion rules are those of the earlier memo: interstates are route code `01` (undocumented by
  the City); ramps and alleys are found by street name. Other ways of picking them were not tested.
- Retired and out-of-service streets are scored as normal streets when their rule is off, with sides
  derived from the lines near them. They are few (13 km).
- Left and right are not matched (an OSM sidewalk on the wrong side can cover a city sidewalk), and the
  derived sides are this project's own, as in the earlier memo.
- Totals only. The segment results stay in `data_root`, not in this repository, because the St. Paul
  street layer has no stated terms.

## Decision needed
1. Accept or not the St. Paul figure (89.4%, B). At the approved 25 m reach the grade is B under every
   variant (worst 86.1%, best 90.0%). It reaches A in six variants, all of which move the reach to
   20 m and apply the 90% rule to the city's derived sides too, a reading we do not recommend. If
   accepted, a fair wording: "89.4%, grade B, derived city sides; B at the 25 m reach under every
   sensitivity check, but within 0.6 points of A."
2. Whether the two earlier memos should say that Minneapolis's A is also not firm under the 90% rule
   (B at 20 and 25 m, A at 30 m). This memo does not edit them.
3. Whether WP0.5 pre-registration should state which reach grades are judged at, since ADR-0003 does
   not mention the reach. No ADR is changed here.
