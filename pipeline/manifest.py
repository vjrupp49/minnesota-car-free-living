"""Check that every entry in data/manifest.yaml records where its data came from.

Run with: uv run python -m pipeline.manifest
"""

import re
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPO_ROOT / "data" / "manifest.yaml"

REQUIRED_FIELDS = (
    "id",
    "name",
    "publisher",
    "url",
    "sha256",
    "license",
    "license_url",
    "attribution",
    "fetch_script",
    "notes",
)
# A source records a release ID or date, or the day it was retrieved if it has no releases.
VERSION_FIELDS = ("release", "retrieved")
# "notes" may be left empty; every other required field needs a value.
MAY_BE_EMPTY = ("notes",)
SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")


def validate(manifest: object, repo_root: Path = REPO_ROOT) -> list[str]:
    """Return a list of problems. An empty list means the manifest is valid."""
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list):
        return ["the manifest needs a top-level 'sources' list"]

    problems = []
    seen_ids = set()
    for number, source in enumerate(manifest["sources"], start=1):
        if not isinstance(source, dict):
            problems.append(f"source #{number}: must be a set of fields")
            continue
        label = source.get("id") or f"source #{number}"

        for field in REQUIRED_FIELDS:
            if field not in source:
                problems.append(f"{label}: missing '{field}'")
            elif field not in MAY_BE_EMPTY and not source[field]:
                problems.append(f"{label}: '{field}' is empty")

        if not any(source.get(field) for field in VERSION_FIELDS):
            problems.append(f"{label}: needs 'release' or 'retrieved'")

        checksum = source.get("sha256")
        if checksum and not SHA256_PATTERN.fullmatch(str(checksum)):
            problems.append(f"{label}: 'sha256' must be 64 lowercase hex characters")

        script = source.get("fetch_script")
        if script and not (repo_root / str(script)).is_file():
            problems.append(f"{label}: fetch_script '{script}' does not exist")

        if source.get("id"):
            if source["id"] in seen_ids:
                problems.append(f"{label}: duplicate id")
            seen_ids.add(source["id"])

    return problems


def main() -> int:
    manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
    problems = validate(manifest)
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print(f"manifest OK: {len(manifest['sources'])} source(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
