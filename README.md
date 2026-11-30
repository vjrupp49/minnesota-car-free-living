# Minnesota Car Free Living

[![CI](https://github.com/vjrupp49/minnesota-car-free-living/actions/workflows/ci.yml/badge.svg)](https://github.com/vjrupp49/minnesota-car-free-living/actions/workflows/ci.yml)

**What is the most car-free-livable address in Minneapolis, the Twin Cities, and Minnesota?**

**Status:** Phase 0: planning and setup. There are no livability scores yet.

## The 60-second idea
- **Car-free livability, not just walkability.** Can you reach food, health care, school, work, transit,
  recreation and civic life on foot, by transit or by wheelchair, safely?
- **Open and reproducible.** The goal: every score breaks down into named indicators with sources, and
  every published number rebuilds from a clean clone. Another US state should be able to rerun the method
  by changing a config file.
- **Winter-aware.** A place that works in July may not work in February, so winter (including skyways and
  snow clearing) is its own scenario.

## How to run
There are no scores to rebuild yet. To set up and test the project, see
[CONTRIBUTING.md](CONTRIBUTING.md#how-to-run).

## How this repo is organized

| Path | What is there |
| --- | --- |
| [`docs/plan/`](docs/plan/PROJECT_PLAN.md) | The living project plan |
| `docs/decisions/` | Decision records |
| `docs/research/` | Research memos |
| `docs/indicators/` | One card per indicator |
| `docs/method/` | The published methodology |
| `config/` | State configs and persona weights |
| `data/` | Source manifest; the data itself is not stored in git |
| `pipeline/` | Processing code |
| `tests/` | Tests. They use a made-up neighbourhood until the Hopkins test region is built |
| `web/` | The map and question pages |
| `notebooks/` | Exploration only |

Code is licensed under [MIT](LICENSE). Planned data licensing is in [DATA_LICENSE.md](DATA_LICENSE.md).
