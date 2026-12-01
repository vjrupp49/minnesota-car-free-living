# Contributing

## How to run
Install [uv](https://docs.astral.sh/uv/), then from the repository root:

```
uv sync
uv run ruff check .
uv run ruff format --check .
uv run python -m pipeline.manifest
uv run pytest
```

uv installs the Python version in `.python-version` and the exact packages in `uv.lock`. CI runs the
same checks on Linux.

### Keeping the environment outside a synced folder (optional)
By default uv puts the environment in a `.venv` folder inside the project. If the project is in a
cloud-synced folder such as OneDrive, `.venv` can instead be a one-line text file giving the path of
an environment somewhere else. It affects only this project, needs no environment variable, and is
git-ignored, so CI does not use it. To set it up, first remove any `.venv` folder, then run these
from the repository root (PowerShell, with a path of your own that holds nothing else):

```
uv venv C:/Users/<you>/mcfl-data/venv
Set-Content -Path .venv -Value "C:/Users/<you>/mcfl-data/venv" -Encoding ascii
uv sync
```

- uv calls redirect files experimental. `pyproject.toml` names the preview feature, which silences
  the warning. Tested on Windows with uv 0.13.10; check again after upgrading uv.
- Give the environment a folder of its own. uv may delete and rebuild it, for example after a Python
  version change.
- If the `.venv` file is missing (in a new clone, say), uv creates a normal `.venv` folder in the
  project without any warning.
- If the target folder is missing, uv stops with a "no `pyvenv.cfg` file" error. Run the `uv venv`
  line again.
- An editor may not follow the file. If so, point it at the environment folder directly.

To set up local settings, copy `config/local.yaml.example` to `config/local.yaml` and point `data_root`
at a folder outside any cloud-synced directory.

The only analysis so far is sidewalk completeness (WP0.3). The first command downloads about 0.4 GB to
`data_root`; the others write their results to `data_root/processed/sidewalk_completeness/<area>/`:

```
uv run python -m pipeline.ingest.fetch --state MN
uv run python -m pipeline.sidewalks.completeness --state MN --area minneapolis
uv run python -m pipeline.sidewalks.completeness --state MN --area st_paul
```

Sensitivity checks on the grade (the 90% rule, each exclusion rule off) rerun with
`uv run python -m pipeline.sidewalks.sensitivity --state MN --area st_paul` and write totals to
`data_root/processed/sidewalk_completeness_sensitivity/<area>/`.

St. Paul records no sidewalk count per street, so its result uses city sides derived from the city's
sidewalk lines (ADR-0004) and is not like-for-like with Minneapolis.

A rerun of the first command on a new machine reports a checksum mismatch if a publisher has changed
its data since the date in `data/manifest.yaml`. The city layers change in place, so this is expected
over time. The target is a one-command rebuild: `make all STATE=MN`.

## Reproducibility (the top rule)
- Every published number must regenerate from a clean clone with one command.
- Every source is fetched by a script, never by hand. Pin it by URL plus release ID or date, record a
  SHA-256 checksum, and add it to `data/manifest.yaml` before using it.
- Never edit raw files. Transformations live in `pipeline/` and write to `interim/` or `processed/`.
- Large data never goes in git.
- Nothing state-specific is hard-coded in `pipeline/`; it goes in `config/states/<ST>.yaml`.
- Notebooks may explore, but any result that matters moves into `pipeline/` with a test.
- Set random seeds and record tool versions in the lockfile.

## Data licenses
Check a source's license before using it (see `DATA_LICENSE.md` and `CLAUDE.md` section 5).
If it is unclear, mark it `license: UNVERIFIED` in the manifest.

## Decisions and research
- A choice that closes off alternatives gets an ADR in `docs/decisions/`.
- Research memos go in `docs/research/`; indicator cards go in `docs/indicators/`.

## Code and Git
- Small commits with clear messages. Use a branch for anything bigger than a small fix.
- Every pipeline step has tests that run in a few minutes. They use a made-up neighbourhood until
  the Hopkins test region is built.
- New dependency: say why in the commit message. No paid services or non-open licenses.
- Never commit secrets, `.env` files or large data. Update `CHANGELOG.md` for visible changes.
