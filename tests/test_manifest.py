import pytest
import yaml

from pipeline.manifest import MANIFEST_PATH, validate


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "fetch.py").write_text("", encoding="utf-8")
    return tmp_path


def good_source(**changes):
    source = {
        "id": "example",
        "name": "Example source",
        "publisher": "Example publisher",
        "url": "https://example.org/data.zip",
        "release": "2026-01-01",
        "sha256": "a" * 64,
        "license": "UNVERIFIED",
        "license_url": "https://example.org/terms",
        "attribution": "Example publisher",
        "fetch_script": "fetch.py",
        "notes": "",
    }
    source.update(changes)
    return source


def test_repository_manifest_is_valid():
    manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert validate(manifest) == []


def test_complete_source_passes(repo):
    assert validate({"sources": [good_source()]}, repo) == []


def test_retrieved_date_can_replace_release(repo):
    source = good_source(retrieved="2026-01-01")
    del source["release"]
    assert validate({"sources": [source]}, repo) == []


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"license": ""}, "'license' is empty"),
        ({"release": ""}, "needs 'release' or 'retrieved'"),
        ({"sha256": "abc123"}, "'sha256' must be"),
        ({"fetch_script": "missing.py"}, "does not exist"),
    ],
)
def test_bad_field_is_reported(repo, changes, expected):
    problems = validate({"sources": [good_source(**changes)]}, repo)
    assert len(problems) == 1
    assert expected in problems[0]


def test_missing_field_is_reported(repo):
    source = good_source()
    del source["publisher"]
    assert validate({"sources": [source]}, repo) == ["example: missing 'publisher'"]


def test_duplicate_id_is_reported(repo):
    problems = validate({"sources": [good_source(), good_source()]}, repo)
    assert problems == ["example: duplicate id"]


@pytest.mark.parametrize("manifest", [None, [], {}, {"sources": None}])
def test_manifest_without_sources_list_is_rejected(manifest):
    assert validate(manifest) == ["the manifest needs a top-level 'sources' list"]
