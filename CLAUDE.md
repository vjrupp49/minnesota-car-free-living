# CLAUDE.md: Minnesota Car Free Living

Orientation for Claude Code. Read this at the start of every session. It is short on purpose; the full
reasoning lives in `docs/plan/PROJECT_PLAN.md` (the living plan). When the two disagree, the plan wins,
and you should point out the mismatch to Vincent so this file can be fixed.

Orientation version: 0.2 (2026-11-25), written against plan v0.2 and compared with plan v0.3 on
2026-11-30. The repo was synced with plan v0.4 the same day. v0.4 gives the same WP0.6 date as
section 2 and explains the WP0.3 difference: section 2 tracks only the completeness analysis, while
the plan's WP0.3 also includes the wider data audit. The rest of this file has not been re-checked
against v0.4.

## 1. What this project is

**Question:** What is the most car-free-livable address in Minneapolis, the Twin Cities, and Minnesota?
Answered with an open, reproducible method that any other US state can rerun by changing a config file.

- "Walkability" here means **car-free livability**: reaching food, health care, school, work, transit,
  recreation and civic life on foot, by transit, or by wheelchair, safely, in every season (winter included).
- Unit of analysis: every residential address in Minnesota. Results also roll up to blocks, neighborhoods, cities.
- Owner: **Vincent** (GitHub `vjrupp49`). Solo passion project and **portfolio piece**: a clean, explainable,
  reproducible repo matters as much as the ranking itself.
- Pace: about 8 to 10 hours a week, ~40 weeks, no deadline. Prefer small, finishable steps.
- Budget: **near zero**. Free and open-source tools only. No paid APIs, no paid data, no paid hosting.

Planning, research memos and reviews happen in Vincent's Claude planning project. Building happens here,
in Claude Code. If a task needs a research decision that is not in the plan, stop and ask instead of inventing one.

## 2. Current phase

> Update this block at every phase gate.

- **Phase 0: Foundations.** **WP0.6** (project folder and repo skeleton) is **done** (2026-11-26).
- **WP1.1** (environment, CI, manifest, push to GitHub) is **done** (2026-11-29).
- **WP0.3** (OSM completeness, Minneapolis vs city sidewalk layers): **done**, result accepted
  (2026-11-29): **91.9%, grade A**. Always report it with the measure (ADR-0004: share of the
  city's recorded sidewalk sides that OSM shows as `footway=sidewalk` ways), the 50% rule (a side
  counts if at least half of its checks find a sidewalk), the 1.9-point margin over the 90% bar, and
  the Park Board gap (43.7% vs 94.5% for city-owned streets). Memo:
  `docs/research/2026-11-29-osm-sidewalk-completeness.md`.
  - Grades (ADR-0003): A is 90% or more; B is 75% to under 90%; no other grades.
  - ADR-0004 is **Provisional**: revisit at WP0.5 pre-registration, before any ranking is published.
  - Untagged footways stay out of the headline. 95.6% overall is a sensitivity figure only; it does
    not include cycleways or `highway=path` shared paths. Whether untagged footways and shared paths
    count as walkable is decided in WP1.2 after a small sample check.
- **St. Paul** (WP0.3 follow-up, 2026-12-01): proposed, not yet accepted: **89.4%, grade B**, 0.58
  points under the 90% bar. Always report it with the measure (ADR-0004, 50% rule) and that the
  city's sides are **derived** from its sidewalk lines, because St. Paul records no count per
  street, so it is not like-for-like with Minneapolis. Memo:
  `docs/research/2026-12-01-st-paul-sidewalk-completeness.md`. Ramsey County is a follow-up.
- **CI test region:** **Hopkins**. The build is **on hold**; do not start it without Vincent. When it
  is built, record it as ADR-0006 (ADR-0005 is reserved for method pre-registration). Until then the
  tests use a made-up neighbourhood.
- MVP target (Phase 1): Minneapolis only, 4 domains, 1 persona, a rough top-10 by about week 10.

## 3. Key decisions (do not re-argue without Vincent)

| Decision | Status |
| --- | --- |
| Name "Minnesota Car Free Living"; public repo `vjrupp49/minnesota-car-free-living` | Decided |
| Audience is a portfolio: clear story, polish, reproducibility over peer-review depth | Decided |
| Near-zero budget: GitHub Pages + PMTiles, no Mapbox or paid APIs | Decided |
| Solo, 8 to 10 hrs/week, about 40 weeks | Decided |
| Walkability = car-free livability (walk, transit, rolling) | Proposed |
| National-first data (OSM, Overture, Census, GTFS) with Minnesota sources as optional upgrades | Proposed |
| Scoring method is chosen and pre-registered **before** anyone looks at the rankings | Proposed |

"Proposed" means build as if it holds, but do not make it harder to change.

## 4. Repository layout

Create and keep this layout (plan section 10). Do not add top-level folders without asking.

```
minnesota-car-free-living/
  README.md                 # opens with the headline answer + map image, then 60-second method, how to run
  CLAUDE.md                 # this file
  docs/
    plan/PROJECT_PLAN.md    # living plan, exported from the planning project; never edit its meaning here
    decisions/              # ADRs: 0001-short-title.md, one per decision
    research/               # one memo per research sprint
    indicators/             # one indicator card per indicator (template in the plan, section 4)
    method/                 # the published methodology, written for non-experts
  config/
    states/MN.yaml          # all state-specific sources, scenarios, overrides
    personas.yaml           # weighting profiles
  data/
    manifest.yaml           # every source: URL, release/date, checksum, license, fetch script
    raw/ interim/ processed/  # git-ignored, rebuilt by the pipeline
  pipeline/                 # ingest, normalize, network, access, score, aggregate, export
  tests/                    # unit tests; made-up neighbourhood data until Hopkins is built
  web/                      # map and question pages (static site)
  notebooks/                # exploration only; never a pipeline step
  .github/                  # CI, issue templates
  CITATION.cff  LICENSE  DATA_LICENSE.md  CONTRIBUTING.md  CHANGELOG.md
```

Pipeline stages, in order: ingest, normalize, build networks (walk, wheelchair, winter), classify
destinations, compute access, score per persona, aggregate, export tiles and tables, website.

## 5. Conventions

### Reproducibility (the top rule)
- Every published number must regenerate from a clean clone with one command (target: `make all STATE=MN`).
- Every source is fetched **by a script**, never by hand. Pin it by URL plus release ID or date, record a
  SHA-256 checksum, and add an entry to `data/manifest.yaml` before using it.
- Never edit raw files. Transformations live in `pipeline/` and write to `interim/` or `processed/`.
- Large data never goes in git. `data/raw`, `data/interim`, `data/processed` are in `.gitignore`.
- Nothing state-specific is hard-coded in `pipeline/`. It goes in `config/states/<ST>.yaml`.
  Minnesota is the first config, not a special case.
- Notebooks may explore, but any result that matters gets moved into `pipeline/` with a test.
- Set random seeds; record tool versions in the lockfile.

### Data provenance and licenses
Each `data/manifest.yaml` entry has: `id`, `name`, `publisher`, `url`, `release` or `retrieved` date,
`sha256`, `license`, `license_url`, `attribution`, `fetch_script`, `notes`.

License rules from the plan (check before using any new source):
- OpenStreetMap is **ODbL**: databases derived from it stay ODbL. Joining OSM with Overture places may make the
  joined output ODbL too. Flag it, do not decide it alone.
- Overture: places are CDLA-Permissive-2.0 or Apache 2.0 by source; transportation and buildings are ODbL.
- UMN Access Across America is **CC BY-NC 4.0**: validation only, never redistributed in `data/` or the site.
- Walk Score is proprietary: benchmark only, within its API terms. **Never scrape it.**
- MnDOT MnCMAT2 is restricted to safety professionals; do not try to access it.
- The MN Geospatial Commons moved from gisdata.mn.gov to gis.data.mn.gov; old URLs may redirect or break.
  Use the new URLs and record them.
- If a license is unclear, mark the source `license: UNVERIFIED` in the manifest and tell Vincent.

Project licenses: code is MIT (ADR-0002). Planned for data:
ODbL where OSM-derived, otherwise CC BY 4.0, explained in `DATA_LICENSE.md`.

### Free-only stack (proposed, to confirm in spikes)
Python, DuckDB, GeoParquet, GeoPandas; OSMnx or pyrosm, Pandana; r5py (Conveyal R5) for transit; H3;
Snakemake or Make; `pyproject.toml` with a lockfile (uv suggested); GitHub Actions for CI;
MapLibre GL JS + PMTiles (Protomaps basemap) on GitHub Pages; Observable Framework or SvelteKit for pages.
Do not add a dependency that needs a paid account, an API key with a cost, or a non-open license.
Adding any new dependency: say why in the commit message.

### Plan, decisions and research docs
- `docs/plan/PROJECT_PLAN.md` is a copy of the living plan, which Vincent edits in his planning project.
  Do not rewrite its content here. If code work shows the plan is wrong, write a note in
  `docs/research/` or propose an ADR, and tell Vincent so the plan can be updated there and re-exported.
- Any choice that closes off alternatives gets an ADR in `docs/decisions/NNNN-short-title.md` with:
  Status (Proposed, Provisional, Accepted, Superseded), Date, Context, Decision, Consequences, Alternatives considered.
  Number sequentially. ADR-0001 records the decisions table in section 3 above.
- Research memos: `docs/research/YYYY-MM-DD-topic.md`: question, sources (with links and access dates),
  findings, decision needed.
- Indicator cards: `docs/indicators/<domain-letter>-<slug>.md`, following the plan's template.
- Update `CHANGELOG.md` for anything a reader of the repo would notice.

### Code and Git
- Small commits with clear messages. Work on a branch for anything bigger than a small fix.
- Tests for every pipeline step, runnable in under a few minutes. They use a made-up neighbourhood
  until the Hopkins test region is built.
- Explain choices in plain language: Vincent is learning as he builds, and the repo is a portfolio.
- Never commit secrets, tokens, `.env` files, or large data.

## 6. Working with Vincent

- **Ask before:** connecting to or pushing to GitHub, creating a public repo, deleting files, installing
  system-level software, downloading anything larger than about 1 GB, choosing a license, or settling a
  Proposed decision.
- Fine without asking: creating folders and files inside the project, running tests, local git commits.
- When a step needs Vincent to do something by hand (install a tool, sign in, approve), say so plainly
  with the exact command or click path.
- End each session with a short summary: what changed, what is next, anything to bring back to the planning project.

## 7. Machine notes (Vincent's computer: Windows)

- Project folder: `C:\Users\vjrup\OneDrive\Desktop\Project\Minnesota Walkability\minnesota-car-free-living`
- The Desktop is synced by **OneDrive**. Large or fast-changing data can slow OneDrive and fill its quota,
  and OneDrive can lock files during sync. Keep the big data cache **outside** OneDrive at
  `C:\Users\vjrup\mcfl-data` and point the pipeline at it through a config setting
  (for example `data_root` in a git-ignored `config/local.yaml`). The `data/` folders in the repo
  stay small or empty.
- The Python environment is **outside OneDrive**, at `C:\Users\vjrup\mcfl-data\venv`. The
  git-ignored file `.venv` in the repo root is a one-line redirect to it, so plain `uv sync` and
  `uv run` work with no environment variable. Do not set `UV_PROJECT_ENVIRONMENT` user-wide: every
  uv project on the computer would share it. A new clone or worktree does not have the redirect, and
  deleting ignored files removes it; uv then creates a `.venv` folder inside OneDrive. Recreate the
  file as shown in `CONTRIBUTING.md`. A checkout with different dependencies needs its own
  environment folder.
- Commit as `vjrupp49@gmail.com` and push with the GitHub account `vjrupp49`. Do not use any other
  email or account. This repo sets it locally; check `git config user.email` in a new clone.
- Inside the Claude desktop app, Windows redirects writes under `AppData`, which breaks uv's Python
  install. There, set `UV_PYTHON_INSTALL_DIR` and `UV_CACHE_DIR` to folders under
  `C:/Users/vjrup/.uv-claude` and `UV_LINK_MODE=copy`. A normal terminal should not need this.
- Use forward slashes or `pathlib` in code so it runs on Windows, macOS and Linux (CI is Linux).
- Line endings: add a `.gitattributes` with `* text=auto eol=lf`.
- Some geospatial packages are easier to install with conda or in WSL on Windows. If a native install fails,
  explain the options to Vincent instead of fighting it.
