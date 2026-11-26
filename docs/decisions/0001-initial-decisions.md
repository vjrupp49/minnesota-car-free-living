# ADR-0001: Initial project decisions

- **Status:** Accepted (as a record; rows marked "Proposed" are not yet settled)
- **Date:** 2026-11-26 (decisions logged in the plan on 2026-11-25)

## Context
Plan v0.2 and its decision log set the project's starting constraints. Recording them here avoids
re-arguing settled questions by accident.

## Decision

| Decision | Status | Reason |
| --- | --- | --- |
| Name "Minnesota Car Free Living"; public repo `vjrupp49/minnesota-car-free-living` | Decided | Owner's choice |
| Audience is a portfolio: clear story, polish, reproducibility over peer-review depth | Decided | Owner's goal for the project |
| Near-zero budget: GitHub Pages + PMTiles, no Mapbox or paid APIs | Decided | The open stack already fits |
| Solo, 8 to 10 hrs/week, about 40 weeks | Decided | Available time; no deadline |
| Walkability = car-free livability (walk, transit, rolling) | Proposed | The project's framing; matches its name |
| National-first data (OSM, Overture, Census, GTFS) with Minnesota sources as optional upgrades | Proposed | Needed to replicate in other states |
| Scoring method is chosen and pre-registered **before** anyone looks at the rankings | Proposed | Credibility of the headline answer |

"Proposed" means: build as if it holds, but do not make it harder to change.

## Consequences
- Every tool, data source and hosting choice must be free and openly licensed.
- State-specific details live in `config/states/<ST>.yaml`.
- No rankings are viewed until the scoring method is pre-registered.
- Changing a "Decided" row, or settling a "Proposed" one, needs the owner's approval and a new ADR.

## Alternatives considered
The plan records Mapbox as a rejected option because of usage fees and vendor lock-in. It records no
alternatives for the other rows.
