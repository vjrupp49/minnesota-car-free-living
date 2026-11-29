"""Download the sources named in a state config and check them against data/manifest.yaml.

Run with: uv run python -m pipeline.ingest.fetch --state MN

Raw files are never changed once written: a file that is already there is only re-checked. Next to
each file, <file>.fetch.json records when it was retrieved and what the publisher said about it.
"""

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

from pipeline import config
from pipeline.manifest import MANIFEST_PATH

USER_AGENT = "open-data-pipeline/0.1"


def sha256_of(path: Path, algorithm: str = "sha256") -> str:
    digest = hashlib.new(algorithm)
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def http_get(url: str, data: dict | None = None, attempts: int = 4) -> bytes:
    """GET a URL, or POST form data, retrying a few times on network errors."""
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    request = urllib.request.Request(url, data=body, headers={"User-Agent": USER_AGENT})
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return response.read()
        except OSError:
            if attempt == attempts:
                raise
            time.sleep(2**attempt)
    raise AssertionError("unreachable")


def download_file(source: dict, target: Path, get=http_get) -> dict:
    target.write_bytes(get(source["url"]))
    info = {}
    if "md5_url" in source:
        expected = get(source["md5_url"]).decode().split()[0]
        actual = sha256_of(target, "md5")
        if actual != expected:
            target.unlink()
            raise RuntimeError(
                f"{source['id']}: MD5 {actual} does not match publisher's {expected}"
            )
        info["publisher_md5"] = expected
    return info


def query_json(url: str, params: dict, get) -> dict:
    reply = json.loads(get(url, params))
    if "error" in reply:
        raise RuntimeError(f"{url}: {reply['error']}")
    return reply


def download_arcgis_layer(source: dict, target: Path, get=http_get) -> dict:
    """Save an ArcGIS feature layer as newline-delimited GeoJSON in WGS84, ordered by object ID.

    The same data always produces the same bytes, so a changed checksum means changed data.
    Pages are requested by "object ID greater than the last one seen", which cannot skip rows.
    """
    layer_url = source["url"]
    id_field = "OBJECTID"
    layer = query_json(layer_url, {"f": "json"}, get)
    where = source["where"]
    expected = query_json(
        f"{layer_url}/query", {"where": where, "returnCountOnly": "true", "f": "json"}, get
    )["count"]

    last_id, written = -1, 0
    partial = target.with_suffix(target.suffix + ".part")
    with partial.open("w", encoding="utf-8", newline="\n") as out:
        while True:
            page = query_json(
                f"{layer_url}/query",
                {
                    "where": f"({where}) AND {id_field} > {last_id}",
                    "outFields": ",".join(source["out_fields"]),
                    "orderByFields": id_field,
                    "resultRecordCount": layer.get("maxRecordCount", 1000),
                    "outSR": 4326,
                    "geometryPrecision": 7,
                    "returnZ": "false",
                    "f": "geojson",
                },
                get,
            )
            features = page["features"]
            if not features:
                break
            for feature in features:
                object_id = feature["properties"][id_field]
                if object_id <= last_id:
                    raise RuntimeError(f"{source['id']}: server did not return rows in order")
                last_id = object_id
                record = {
                    "type": "Feature",
                    "properties": feature["properties"],
                    "geometry": feature["geometry"],
                }
                out.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
            written += len(features)
            if written % 20000 < len(features):
                print(f"  {written:,} of {expected:,}", flush=True)

    if written != expected:
        raise RuntimeError(f"{source['id']}: got {written} features, server counted {expected}")
    partial.replace(target)

    info = {"features": written}
    edited = layer.get("editingInfo", {}).get("dataLastEditDate")
    if edited:
        info["layer_data_last_edit"] = dt.datetime.fromtimestamp(edited / 1000, dt.UTC).isoformat()
    return info


DOWNLOADERS = {"file": download_file, "arcgis_layer": download_arcgis_layer}


def manifest_checksums(path: Path = MANIFEST_PATH) -> dict[str, str]:
    manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {entry["id"]: entry["sha256"] for entry in manifest["sources"]}


def fetch(source: dict, root: Path, get=http_get) -> str:
    """Download one source if it is not already there, and return its checksum."""
    target = config.raw_path(root, source)
    if not target.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        print(f"{source['id']}: downloading", flush=True)
        info = DOWNLOADERS[source["kind"]](source, target, get)
        info.update(
            url=source["url"],
            retrieved=dt.date.today().isoformat(),
            sha256=sha256_of(target),
            bytes=target.stat().st_size,
        )
        if "where" in source:
            info["where"] = source["where"]
        sidecar = target.with_name(target.name + ".fetch.json")
        sidecar.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return sha256_of(target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, help="state code, for example MN")
    parser.add_argument("--source", action="append", help="only this source id (repeatable)")
    args = parser.parse_args()

    root = config.data_root()
    recorded = manifest_checksums()
    failures = 0
    for source in config.sources(config.load_state(args.state)):
        if args.source and source["id"] not in args.source:
            continue
        checksum = fetch(source, root)
        if source["id"] not in recorded:
            print(f"{source['id']}: sha256 {checksum} -- not in data/manifest.yaml yet")
        elif recorded[source["id"]] == checksum:
            print(f"{source['id']}: matches the manifest")
        else:
            failures += 1
            print(
                f"{source['id']}: CHECKSUM MISMATCH. File has {checksum}, "
                f"manifest has {recorded[source['id']]}. The publisher's data may have changed."
            )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
