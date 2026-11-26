# Contributing

## How to run
There is no pipeline yet. The environment and CI arrive in WP1.1. The target is a one-command rebuild:
`make all STATE=MN`.

To set up local settings, copy `config/local.yaml.example` to `config/local.yaml` and point `data_root`
at a folder outside any cloud-synced directory.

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
- Every pipeline step has tests that run on the tiny test region in a few minutes.
- New dependency: say why in the commit message. No paid services or non-open licenses.
- Never commit secrets, `.env` files or large data. Update `CHANGELOG.md` for visible changes.
