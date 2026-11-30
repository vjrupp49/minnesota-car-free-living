# ADR-0003: Sidewalk completeness grade A threshold is 90%

- **Status:** Accepted
- **Date:** 2026-11-29 (amended 2026-11-29: exactly 90% earns an A; grade B added)

## Context
WP0.3 measures how complete OpenStreetMap sidewalk mapping is compared with city sidewalk data. The
project owner set the threshold for the top grade, A. After the first WP0.3 result, the owner also
settled what happens at exactly 90% and set the range for grade B.

## Decision
| Grade | Sidewalk completeness |
| --- | --- |
| A | **90% or more.** Exactly 90% earns an A. |
| B | 75% to under 90% |

No other grades are defined. A value under 75% has no grade.

How completeness is measured is not settled here; see ADR-0004.

## Consequences
- The WP0.3 analysis uses these thresholds. It applies them before any rounding, so a value such as
  89.96% is a B even though it displays as 90.0%.
- What a grade means depends on the measure, so the two must be reported together.
- Changing a threshold needs a new ADR that supersedes this one.

## Alternatives considered
None recorded.
