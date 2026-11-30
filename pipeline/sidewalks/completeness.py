"""How complete is OpenStreetMap sidewalk mapping compared with a city's own sidewalk data?

Two measures (ADR-0004):

A. Street sides (headline). The city records 0, 1 or 2 sidewalks per street segment. We count the
   sides on which OSM shows a sidewalk and ask what share of the city's sides OSM covers:
       sum(min(OSM sides, city sides) x length) / sum(city sides x length)
B. Edge matching (cross-check). The share of the length of the city's sidewalk edge lines that has
   an OSM sidewalk line within a few metres.

OSM is counted at three levels: 1 = ways tagged footway=sidewalk; 2 = level 1 plus sidewalk=* tags
on streets; 3 = level 1 plus footways with no footway tag (geometry only, no street tags).

Run with: uv run python -m pipeline.sidewalks.completeness --state MN --area minneapolis
"""

import argparse
import csv
import io
import json
import math
import sys
import zipfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
import shapefile
import shapely
from pyproj import Transformer

from pipeline import config
from pipeline.ingest.fetch import manifest_checksums, sha256_of
from pipeline.manifest import MANIFEST_PATH
from pipeline.sidewalks import osm
from pipeline.sidewalks.sides import Segments, count_sides, sample_line, side_hits

LEVELS = ("l1", "l2", "l3")
BOUNDARY_CRS = "EPSG:4269"  # Census TIGER files use NAD83
WGS84 = "EPSG:4326"


# --- reading -------------------------------------------------------------------------------------


def verified_inputs(root: Path, wanted: dict[str, dict], recorded: dict[str, str]) -> dict:
    """Paths to the raw files, only if each one matches its checksum in the manifest."""
    paths = {}
    for name, source in wanted.items():
        path = config.raw_path(root, source)
        if not path.is_file():
            raise SystemExit(f"{path} is missing; run pipeline.ingest.fetch first")
        if source["id"] not in recorded:
            raise SystemExit(f"{source['id']} is not in data/manifest.yaml")
        if sha256_of(path) != recorded[source["id"]]:
            raise SystemExit(f"{source['id']}: the file does not match the manifest checksum")
        paths[name] = path
    return paths


def read_boundary(zip_path: Path, match: dict) -> shapely.Geometry:
    """The one polygon in a zipped shapefile whose attributes equal `match`."""
    with zipfile.ZipFile(zip_path) as archive:
        members = {Path(n).suffix.lower().lstrip("."): n for n in archive.namelist()}
        parts = {kind: io.BytesIO(archive.read(members[kind])) for kind in ("shp", "shx", "dbf")}
    with shapefile.Reader(**parts) as reader:
        found = [
            shapely.geometry.shape(item.shape.__geo_interface__)
            for item in reader.iterShapeRecords()
            if all(str(item.record.as_dict()[key]) == str(value) for key, value in match.items())
        ]
    if len(found) != 1:
        raise SystemExit(f"expected one boundary matching {match}, found {len(found)}")
    return found[0]


def read_geojsonl(path: Path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def line_parts(geometry: dict | None) -> list[np.ndarray]:
    if not geometry:
        return []
    coords = geometry["coordinates"]
    if geometry["type"] == "LineString":
        coords = [coords]
    elif geometry["type"] != "MultiLineString":
        raise ValueError(f"expected lines, got {geometry['type']}")
    return [np.array(part, dtype=float)[:, :2] for part in coords if len(part) >= 2]


class Projector:
    def __init__(self, source_crs: str, target_crs: str):
        self._transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)

    def coords(self, coords: np.ndarray) -> np.ndarray:
        x, y = self._transformer.transform(coords[:, 0], coords[:, 1])
        return np.column_stack([x, y])

    def geometry(self, geometry: shapely.Geometry) -> shapely.Geometry:
        return shapely.transform(geometry, self.coords)


# --- measure A: street sides ---------------------------------------------------------------------


def load_streets(path: Path, spec: dict, to_metres: Projector, area, tolerance: float):
    """Split the city's street segments into those we score and a count of those left out."""
    names = spec["fields"]
    excluded_types = {
        kind: reason for reason, kinds in spec["excluded_street_types"].items() for kind in kinds
    }
    nearby = area.buffer(tolerance)
    shapely.prepare(nearby)

    kept, dropped = [], {}

    def drop(reason: str, length: float):
        entry = dropped.setdefault(reason, {"segments": 0, "km": 0.0})
        entry["segments"] += 1
        entry["km"] += length / 1000

    for feature in read_geojsonl(path):
        properties = feature["properties"]
        original = line_parts(feature["geometry"])
        if not original:
            drop("no geometry", 0)
            continue
        parts = [to_metres.coords(part) for part in original]
        line = shapely.MultiLineString(parts)
        count = properties[names["sidewalk_count"]]
        if properties[names["street_type"]] in excluded_types:
            drop(excluded_types[properties[names["street_type"]]], line.length)
        elif not nearby.contains(line.interpolate(0.5, normalized=True)):
            drop("outside the boundary", line.length)
        elif count is None:
            drop("blank sidewalk count", line.length)
        elif count not in (0, 1, 2):
            drop("unexpected sidewalk count", line.length)
        else:
            kept.append(
                {
                    "id": properties[names["id"]],
                    "street": properties.get(names["name"]),
                    "street_type": properties[names["street_type"]],
                    "owner": properties[names["owner"]] or "(blank)",
                    "partial_gap": properties[names["partial_gap"]] == spec["partial_gap_value"],
                    "city_sides": int(count),
                    "length_m": line.length,
                    "parts": parts,
                    "lonlat": original,
                }
            )
    for entry in dropped.values():
        entry["km"] = round(entry["km"], 2)
    return kept, dropped


def sample_streets(streets: list[dict], spacing: float, trim: float):
    """All checks for all segments: points, directions and which segment each belongs to."""
    points, units, owner = [np.empty((0, 2))], [np.empty((0, 2))], [np.empty(0, dtype=int)]
    for index, street in enumerate(streets):
        for part in street["parts"]:
            p, u = sample_line(part, spacing, trim)
            points.append(p)
            units.append(u)
            owner.append(np.full(len(p), index))
    return np.concatenate(points), np.concatenate(units), np.concatenate(owner)


def tag_hits(points, units, streets: Segments, tags: list, max_distance, max_angle_deg):
    """For each check, what nearby parallel OSM streets say with sidewalk=* tags.

    Returns (checks, 2) left/right hits, plus a per-check "has a sidewalk, side not stated" flag.
    Left and right are from the city segment's point of view, so they are swapped when the OSM way
    is drawn in the opposite direction.
    """
    hits = np.zeros((len(points), 2), dtype=bool)
    unknown = np.zeros(len(points), dtype=bool)
    if not len(points) or not len(streets.geometry):
        return hits, unknown
    check, piece = streets.tree.query(
        shapely.points(points), predicate="dwithin", distance=max_distance
    )
    dot = np.sum(units[check] * streets.direction[piece], axis=1)
    parallel = np.abs(dot) >= math.cos(math.radians(max_angle_deg))
    check, piece, dot = check[parallel], piece[parallel], dot[parallel]
    if not len(check):
        return hits, unknown
    values = np.array(tags, dtype=bool)[streets.owner[piece]]
    same = dot > 0
    left = np.where(same, values[:, 0], values[:, 1])
    right = np.where(same, values[:, 1], values[:, 0])
    hits[check[left], 0] = True
    hits[check[right], 1] = True
    unknown[check[values[:, 2]]] = True
    return hits, unknown


def score_streets(
    streets, points, units, owner, targets: dict, tagged: Segments, tags, settings, reach
):
    """Sides found for every segment, for each OSM level and for the city's own edge lines."""
    hits = {name: side_hits(points, units, target, reach) for name, target in targets.items()}
    from_tags, unknown = tag_hits(
        points,
        units,
        tagged,
        tags,
        settings["tag_match"]["max_distance_m"],
        settings["tag_match"]["max_angle_deg"],
    )
    hits["l2"] = hits["l1"] | from_tags
    min_share = settings["street_sides"]["min_side_share"]

    starts = np.searchsorted(owner, np.arange(len(streets)), side="left")
    ends = np.searchsorted(owner, np.arange(len(streets)), side="right")
    rows = []
    for start, end in zip(starts, ends, strict=True):
        row = {"checks": int(end - start)}
        for name, values in hits.items():
            sides, left, right = count_sides(values[start:end], min_share)
            if name == "l2" and sides == 0 and end > start:
                # sidewalk=yes does not say which side, so it can establish one side only.
                stated = unknown[start:end] | values[start:end].any(axis=1)
                sides = int(stated.mean() >= min_share)
            row[f"{name}_sides"] = sides
            if name == "l1":
                row["l1_left"], row["l1_right"] = left, right
        rows.append(row)
    return rows


def percent(part: float, whole: float) -> float | None:
    return None if whole == 0 else 100 * part / whole


def summarize(streets: list[dict], rows: list[dict], level: str, keep=lambda s, r: True) -> dict:
    pairs = [(s, r) for s, r in zip(streets, rows, strict=True) if keep(s, r)]
    length = np.array([s["length_m"] for s, _ in pairs], dtype=float)
    city = np.array([s["city_sides"] for s, _ in pairs], dtype=int)
    found = np.array([r[f"{level}_sides"] for _, r in pairs], dtype=int)
    city_side_m = float(np.sum(city * length))
    covered_m = float(np.sum(np.minimum(found, city) * length))
    exact, more, fewer = found == city, found > city, found < city
    return {
        "segments": len(pairs),
        "street_km": float(length.sum()) / 1000,
        "city_side_km": city_side_m / 1000,
        "covered_side_km": covered_m / 1000,
        "coverage_pct": percent(covered_m, city_side_m),
        "exact_agreement_pct_segments": percent(int(exact.sum()), len(pairs)),
        "exact_agreement_pct_length": percent(float(length[exact].sum()), float(length.sum())),
        "osm_more_sides_segments": int(more.sum()),
        "osm_more_sides_extra_side_km": float(np.sum(np.maximum(found - city, 0) * length)) / 1000,
        "osm_fewer_sides_segments": int(fewer.sum()),
    }


def agreement_table(streets: list[dict], rows: list[dict], column: str) -> list[list[int]]:
    """table[city sides][other sides] = number of segments."""
    table = [[0, 0, 0] for _ in range(3)]
    for street, row in zip(streets, rows, strict=True):
        table[street["city_sides"]][row[column]] += 1
    return table


# --- measure B: edge matching --------------------------------------------------------------------


def cut_into_pieces(lines: list[np.ndarray], piece_length: float):
    """Midpoints and lengths of short pieces covering every line."""
    midpoints, lengths, owners = [np.empty((0, 2))], [np.empty(0)], [np.empty(0, dtype=int)]
    for owner, coords in enumerate(lines):
        start, delta = coords[:-1], np.diff(coords, axis=0)
        step = np.hypot(delta[:, 0], delta[:, 1])
        count = np.ceil(step / piece_length).astype(int)
        if not count.sum():
            continue
        segment = np.repeat(np.arange(len(step)), count)
        number = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
        fraction = (number + 0.5) / count[segment]
        midpoints.append(start[segment] + delta[segment] * fraction[:, None])
        lengths.append(step[segment] / count[segment])
        owners.append(np.full(len(segment), owner))
    return np.concatenate(midpoints), np.concatenate(lengths), np.concatenate(owners)


def distance_to_nearest(points: np.ndarray, targets: Segments, limit: float) -> np.ndarray:
    """Distance from each point to the nearest target, or infinity if none is within `limit`."""
    result = np.full(len(points), np.inf)
    if not len(points) or not len(targets.geometry):
        return result
    for first in range(0, len(points), 200_000):
        chunk = shapely.points(points[first : first + 200_000])
        (index, _), distance = targets.tree.query_nearest(
            chunk, max_distance=limit, return_distance=True, all_matches=False
        )
        result[first + index] = distance
    return result


def match_edges(edges, kinds, targets: dict, area, settings) -> dict:
    midpoints, lengths, owners = cut_into_pieces(edges, settings["piece_length_m"])
    shapely.prepare(area)
    inside = shapely.contains_xy(area, midpoints[:, 0], midpoints[:, 1])
    midpoints, lengths, owners = midpoints[inside], lengths[inside], owners[inside]
    piece_kind = np.array(kinds, dtype=object)[owners]
    distances = sorted(set(settings["distance_sensitivity_m"]) | {settings["distance_m"]})

    result = {"edge_km": float(lengths.sum()) / 1000, "by_level": {}}
    for level, target in targets.items():
        nearest = distance_to_nearest(midpoints, target, max(distances))
        shares = {}
        for limit in distances:
            near = nearest <= limit
            shares[str(limit)] = {
                "all": percent(float(lengths[near].sum()), float(lengths.sum())),
                "by_edge_type": {
                    kind: percent(
                        float(lengths[near & (piece_kind == kind)].sum()),
                        float(lengths[piece_kind == kind].sum()),
                    )
                    for kind in sorted(set(piece_kind))
                },
            }
        result["by_level"][level] = shares
    return result


# --- putting it together -------------------------------------------------------------------------


def grade(coverage_pct: float | None, a_threshold: float, b_threshold: float) -> str:
    """Grade per ADR-0003: a value at a threshold earns that grade. Nothing is defined below B."""
    if coverage_pct is None:
        return "not measured"

    def reaches(threshold: float) -> bool:
        # Allow for floating-point error, so a value that is exactly the threshold counts.
        return coverage_pct >= threshold or math.isclose(
            coverage_pct, threshold, rel_tol=0, abs_tol=1e-9
        )

    if reaches(a_threshold):
        return "A"
    if reaches(b_threshold):
        return "B"
    return "no grade defined"


def analyse(area_config: dict, settings: dict, paths: dict):
    to_metres = Projector(WGS84, area_config["projected_crs"])
    boundary_lonlat = read_boundary(paths["boundary"], area_config["boundary_match"])
    area = Projector(BOUNDARY_CRS, area_config["projected_crs"]).geometry(boundary_lonlat)

    min_lon, min_lat, max_lon, max_lat = boundary_lonlat.bounds
    margin = 0.003  # a few hundred metres, comfortably more than any search distance
    ways = osm.read_ways(
        paths["osm"], (min_lon - margin, min_lat - margin, max_lon + margin, max_lat + margin)
    )
    sidewalks = [to_metres.coords(c) for c in ways.sidewalks]
    untagged = [to_metres.coords(c) for c in ways.untagged_footways]
    tagged = Segments([to_metres.coords(c) for c, _ in ways.tagged_streets])
    tags = [sides for _, sides in ways.tagged_streets]

    edge_lines, edge_kinds = [], []
    for feature in read_geojsonl(paths["edges"]):
        for part in line_parts(feature["geometry"]):
            edge_lines.append(to_metres.coords(part))
            edge_kinds.append(feature["properties"][area_config["sidewalk_edges"]["type_field"]])

    sides = settings["street_sides"]
    streets, dropped = load_streets(
        paths["streets"],
        area_config["street_inventory"],
        to_metres,
        area,
        sides["boundary_tolerance_m"],
    )
    points, units, owner = sample_streets(streets, sides["sample_spacing_m"], sides["end_trim_m"])

    targets = {
        "l1": Segments(sidewalks),
        "l3": Segments(sidewalks + untagged),
        "city_edge": Segments(edge_lines),
    }
    by_reach = {
        reach: score_streets(streets, points, units, owner, targets, tagged, tags, settings, reach)
        for reach in sorted(set(sides["reach_sensitivity_m"]) | {sides["reach_m"]})
    }
    rows = by_reach[sides["reach_m"]]

    overall = {level: summarize(streets, rows, level) for level in LEVELS}
    shortest = 2 * sides["end_trim_m"]
    street_sides = {
        "overall": overall,
        "by_owner": {
            name: {
                level: summarize(streets, rows, level, lambda s, r, n=name: s["owner"] == n)
                for level in LEVELS
            }
            for name in sorted({s["owner"] for s in streets})
        },
        "by_partial_gap": {
            label: {
                level: summarize(streets, rows, level, lambda s, r, f=flag: s["partial_gap"] == f)
                for level in LEVELS
            }
            for label, flag in (("partial gap", True), ("no partial gap", False))
        },
        "by_reach_m": {
            str(reach): {
                level: summarize(streets, reach_rows, level)["coverage_pct"] for level in LEVELS
            }
            for reach, reach_rows in by_reach.items()
        },
        "short_segments": {
            "note": f"segments no longer than {shortest} m are judged from one check at the middle",
            "segments": sum(s["length_m"] <= shortest for s in streets),
            "coverage_pct_without_them": {
                level: summarize(streets, rows, level, lambda s, r: s["length_m"] > shortest)[
                    "coverage_pct"
                ]
                for level in LEVELS
            },
        },
    }

    city_check = {
        "note": "the city's sidewalk count compared with sides found from its own edge lines",
        "table_count_by_edge_sides": agreement_table(streets, rows, "city_edge_sides"),
        "by_reach_m_exact_agreement_pct": {
            str(reach): percent(
                sum(
                    s["city_sides"] == r["city_edge_sides"]
                    for s, r in zip(streets, reach_rows, strict=True)
                ),
                len(streets),
            )
            for reach, reach_rows in by_reach.items()
        },
        "coverage_pct_where_city_sources_agree": {
            level: summarize(
                streets, rows, level, lambda s, r: s["city_sides"] == r["city_edge_sides"]
            )["coverage_pct"]
            for level in LEVELS
        },
    }

    edge_match = match_edges(
        edge_lines,
        edge_kinds,
        {"l1": targets["l1"], "l3": targets["l3"]},
        area,
        settings["edge_match"],
    )

    headline = overall["l1"]["coverage_pct"]
    a_threshold = settings["grade_a_threshold_pct"]
    b_threshold = settings["grade_b_threshold_pct"]
    results = {
        # What the grade must be reported with travels in this block.
        "headline": {
            "measure": "A (street sides), OSM level 1 (ADR-0004, provisional)",
            "side_rule": (
                f"a side counts if at least {sides['min_side_share']:.0%} of its checks "
                "find a sidewalk"
            ),
            "coverage_pct": headline,
            "grade": grade(headline, a_threshold, b_threshold),
            "grade_a_threshold_pct": a_threshold,
            "grade_b_threshold_pct": b_threshold,
            "points_above_grade_a_threshold": (
                None if headline is None else headline - a_threshold
            ),
            "coverage_pct_by_owner": {
                name: levels["l1"]["coverage_pct"]
                for name, levels in street_sides["by_owner"].items()
            },
        },
        "street_sides": street_sides,
        "street_sides_agreement_tables": {
            level: agreement_table(streets, rows, f"{level}_sides") for level in LEVELS
        },
        "excluded_segments": dropped,
        "city_count_check": city_check,
        "edge_match": edge_match,
        "osm_ways_read": {
            "sidewalk": len(ways.sidewalks),
            "untagged_footway": len(ways.untagged_footways),
            "street": ways.streets,
            "street_with_sidewalk_tags": len(ways.tagged_streets),
        },
        "settings": settings,
    }
    return results, streets, rows


def segment_records(streets: list[dict], rows: list[dict]):
    for street, row in zip(streets, rows, strict=True):
        properties = {k: v for k, v in street.items() if k not in ("parts", "lonlat")}
        properties["length_m"] = round(properties["length_m"], 1)
        properties.update(row)
        lines = [part.tolist() for part in street["lonlat"]]
        geometry = (
            {"type": "LineString", "coordinates": lines[0]}
            if len(lines) == 1
            else {"type": "MultiLineString", "coordinates": lines}
        )
        yield properties, geometry


def write_outputs(
    folder: Path, results: dict, streets: list[dict], rows: list[dict], attribution: str
) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    records = list(segment_records(streets, rows))
    collection = {
        "type": "FeatureCollection",
        "license": "ODbL-1.0",
        "attribution": attribution,
        "features": [{"type": "Feature", "properties": p, "geometry": g} for p, g in records],
    }
    (folder / "segments.geojson").write_text(json.dumps(collection), encoding="utf-8")
    with (folder / "segments.csv").open("w", encoding="utf-8", newline="") as handle:
        if records:
            writer = csv.DictWriter(handle, fieldnames=list(records[0][0]))
            writer.writeheader()
            writer.writerows(p for p, _ in records)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True)
    parser.add_argument("--area", required=True, help="a block under sidewalk_layers")
    args = parser.parse_args()

    state = config.load_state(args.state)
    area_config = state["sidewalk_layers"][args.area]
    settings = config.load_yaml(config.CONFIG_DIR / "sidewalk_completeness.yaml")
    root = config.data_root()
    wanted = {
        "boundary": state["boundary"],
        "osm": state["osm_extract"],
        "streets": area_config["street_inventory"],
        "edges": area_config["sidewalk_edges"],
    }
    recorded = manifest_checksums(MANIFEST_PATH)
    paths = verified_inputs(root, wanted, recorded)

    results, streets, rows = analyse(area_config, settings, paths)
    results = {
        "state": args.state,
        "area": args.area,
        "inputs": {
            name: {"id": s["id"], "sha256": recorded[s["id"]]} for name, s in wanted.items()
        },
        "versions": {p: version(p) for p in ("numpy", "osmium", "pyproj", "pyshp", "shapely")},
        **results,
    }
    folder = root / "processed" / "sidewalk_completeness" / args.area
    write_outputs(folder, results, streets, rows, area_config["attribution"])
    print(json.dumps(results, indent=2))
    print(f"\nwritten to {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
