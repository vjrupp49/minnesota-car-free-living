"""Tests for the sidewalk completeness analysis, on a tiny made-up neighbourhood.

The fixture is four short east-west streets, 200 m long, about 200 m apart. It is built in code, in
metres, then converted to longitude and latitude. Each street tests one situation:

  A  city says 2; OSM has separately drawn sidewalks on both sides        -> 2 of 2 at level 1
  B  city says 2; OSM draws the north side; the street is tagged for the
     south side (and drawn westward, so "right" in OSM means north...)    -> 1 at level 1, 2 at 2
  C  city says 1; OSM has only an untagged footway                         -> 0 at level 1, 1 at 3
  D  city says 0; OSM shows one sidewalk                                   -> OSM has more
Plus an interstate and a street with a blank count, which must be left out.
"""

import io
import json
import zipfile

import numpy as np
import pytest
import shapefile
from pyproj import Transformer

from pipeline import config
from pipeline.ingest import fetch
from pipeline.sidewalks import completeness, osm
from pipeline.sidewalks.sides import Segments, count_sides, sample_line, side_hits

CRS = "EPSG:32615"
ORIGIN = np.array([480_000.0, 4_980_000.0])
TO_LONLAT = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)


def lonlat(points):
    metres = np.array(points, dtype=float) + ORIGIN
    x, y = TO_LONLAT.transform(metres[:, 0], metres[:, 1])
    return [[round(float(a), 7), round(float(b), 7)] for a, b in zip(x, y, strict=True)]


def line(y, x0=0, x1=200):
    return [[x0, y], [x1, y]]


# --- geometry ------------------------------------------------------------------------------------


def test_sample_line_skips_the_ends_and_spaces_checks():
    points, unit = sample_line(np.array(line(0), dtype=float), spacing=10, trim=15)
    assert points[0, 0] == pytest.approx(15)
    assert points[-1, 0] == pytest.approx(185)
    assert len(points) == 18
    assert np.allclose(unit, [1, 0])


def test_short_line_gets_one_check_in_the_middle():
    points, _ = sample_line(np.array(line(0, 0, 20), dtype=float), spacing=10, trim=15)
    assert points.tolist() == [[10, 0]]


def test_sides_are_relative_to_the_direction_of_travel():
    north = Segments([np.array(line(8), dtype=float)])
    eastward = sample_line(np.array(line(0), dtype=float), 10, 15)
    westward = sample_line(np.array(line(0)[::-1], dtype=float), 10, 15)
    assert count_sides(side_hits(*eastward, north, 25), 0.5) == (1, True, False)
    assert count_sides(side_hits(*westward, north, 25), 0.5) == (1, False, True)


def test_a_sidewalk_beyond_reach_is_not_counted():
    far = Segments([np.array(line(30), dtype=float)])
    checks = sample_line(np.array(line(0), dtype=float), 10, 15)
    assert count_sides(side_hits(*checks, far, 25), 0.5)[0] == 0


@pytest.mark.parametrize(("end", "sides"), [(70, 0), (130, 1)])
def test_a_side_needs_half_of_the_checks(end, sides):
    partial = Segments([np.array(line(8, 0, end), dtype=float)])
    checks = sample_line(np.array(line(0), dtype=float), 10, 15)
    assert count_sides(side_hits(*checks, partial, 25), 0.5)[0] == sides


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        ({"sidewalk": "both"}, (True, True, False)),
        ({"sidewalk": "left"}, (True, False, False)),
        ({"sidewalk": "yes"}, (False, False, True)),
        ({"sidewalk": "separate"}, (False, False, False)),
        ({"sidewalk": "no"}, (False, False, False)),
        ({"sidewalk:both": "yes"}, (True, True, False)),
        ({"sidewalk:right": "yes", "sidewalk:left": "separate"}, (False, True, False)),
    ],
)
def test_tag_sides(tags, expected):
    assert osm.tag_sides(tags) == expected


def test_edge_pieces_keep_total_length():
    midpoints, lengths, owners = completeness.cut_into_pieces(
        [np.array([[0, 0], [5, 0], [5, 3]], dtype=float)], 2
    )
    assert lengths.sum() == pytest.approx(8)
    assert len(midpoints) == 5
    assert set(owners) == {0}


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (90.01, "A"),
        (90.0, "A"),
        (89.99, "B"),
        (75.0, "B"),
        (74.99, "no grade defined"),
        (None, "not measured"),
    ],
)
def test_grade(value, expected):
    assert completeness.grade(value, 90, 75) == expected


# --- the whole analysis --------------------------------------------------------------------------


def write_boundary(path):
    ring = lonlat([[-100, -100], [-100, 800], [400, 800], [400, -100], [-100, -100]])
    parts = {kind: io.BytesIO() for kind in ("shp", "shx", "dbf")}
    with shapefile.Writer(**parts, shapeType=shapefile.POLYGON) as writer:
        writer.field("GEOID", "C")
        writer.poly([ring])
        writer.record("TEST1")
    with zipfile.ZipFile(path, "w") as archive:
        for kind, buffer in parts.items():
            archive.writestr(f"places.{kind}", buffer.getvalue())


def write_osm(path):
    ways = [
        (line(8), {"highway": "footway", "footway": "sidewalk"}),
        (line(-8), {"highway": "footway", "footway": "sidewalk"}),
        (line(208), {"highway": "footway", "footway": "sidewalk"}),
        # Drawn westward, so its "left" is the south side.
        (line(200)[::-1], {"highway": "residential", "sidewalk:left": "yes"}),
        (line(408), {"highway": "footway"}),
        (line(608), {"highway": "footway", "footway": "sidewalk"}),
        (line(592), {"highway": "footway", "footway": "crossing"}),
    ]
    nodes, elements, next_node = [], [], 1
    for number, (coords, tags) in enumerate(ways, start=1):
        refs = []
        for lon, lat in lonlat(coords):
            nodes.append(f'<node id="{next_node}" version="1" lat="{lat}" lon="{lon}"/>')
            refs.append(f'<nd ref="{next_node}"/>')
            next_node += 1
        tag_xml = "".join(f'<tag k="{k}" v="{v}"/>' for k, v in tags.items())
        elements.append(f'<way id="{number}" version="1">{"".join(refs)}{tag_xml}</way>')
    path.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<osm version="0.6">\n'
        + "\n".join(nodes + elements)
        + "\n</osm>\n",
        encoding="utf-8",
    )


def write_geojsonl(path, features):
    path.write_text(
        "".join(
            json.dumps(
                {
                    "type": "Feature",
                    "properties": properties,
                    "geometry": {"type": "LineString", "coordinates": lonlat(coords)},
                }
            )
            + "\n"
            for coords, properties in features
        ),
        encoding="utf-8",
    )


def street(number, count, kind="LOCAL", gap="N"):
    return {
        "ID": number,
        "NAME": f"S{number}",
        "WALKS": count,
        "TYPE": kind,
        "GAP": gap,
        "OWN": "C",
    }


AREA = {
    "boundary_match": {"GEOID": "TEST1"},
    "projected_crs": CRS,
    "attribution": "test",
    "street_inventory": {
        "fields": {
            "id": "ID",
            "name": "NAME",
            "sidewalk_count": "WALKS",
            "street_type": "TYPE",
            "partial_gap": "GAP",
            "owner": "OWN",
        },
        "partial_gap_value": "Y",
        "excluded_street_types": {"interstate": ["INTERSTATE"]},
    },
    "sidewalk_edges": {"type_field": "TYPE"},
}


@pytest.fixture
def analysis(tmp_path):
    paths = {
        "boundary": tmp_path / "places.zip",
        "osm": tmp_path / "tiny.osm",
        "streets": tmp_path / "streets.geojsonl",
        "edges": tmp_path / "edges.geojsonl",
    }
    write_boundary(paths["boundary"])
    write_osm(paths["osm"])
    write_geojsonl(
        paths["streets"],
        [
            (line(0), street(1, 2)),
            (line(200), street(2, 2)),
            (line(400), street(3, 1, gap="Y")),
            (line(600), street(4, 0)),
            (line(700), street(5, 0, kind="INTERSTATE")),
            (line(750), street(6, None)),
            (line(5000), street(7, 2)),
        ],
    )
    # City edges: both edges of each sidewalk, matching the city's counts.
    edges = [7, 9, -7, -9, 207, 209, 191, 193, 407, 409]
    write_geojsonl(paths["edges"], [(line(y), {"TYPE": "WALK"}) for y in edges])
    settings = config.load_yaml(config.CONFIG_DIR / "sidewalk_completeness.yaml")
    return completeness.analyse(AREA, settings, paths)


def test_sides_found_per_street_at_each_level(analysis):
    _, streets, rows = analysis
    found = {
        s["id"]: (r["l1_sides"], r["l2_sides"], r["l3_sides"])
        for s, r in zip(streets, rows, strict=True)
    }
    assert found == {1: (2, 2, 2), 2: (1, 2, 1), 3: (0, 0, 1), 4: (1, 1, 1)}


def test_headline_does_not_reward_extra_sides(analysis):
    results, _, _ = analysis
    overall = results["street_sides"]["overall"]
    # City has 5 sides. Level 1 covers 3; street 4's extra OSM side adds nothing.
    assert overall["l1"]["coverage_pct"] == pytest.approx(60, abs=0.01)
    assert overall["l2"]["coverage_pct"] == pytest.approx(80, abs=0.01)
    assert overall["l3"]["coverage_pct"] == pytest.approx(80, abs=0.01)
    assert overall["l1"]["osm_more_sides_segments"] == 1
    assert results["headline"]["grade"] == "no grade defined"
    assert results["headline"]["points_above_grade_a_threshold"] == pytest.approx(-30, abs=0.01)
    assert "at least 50%" in results["headline"]["side_rule"]


def test_excluded_segments_are_counted_by_reason(analysis):
    results, _, _ = analysis
    assert {k: v["segments"] for k, v in results["excluded_segments"].items()} == {
        "interstate": 1,
        "blank sidewalk count": 1,
        "outside the boundary": 1,
    }


def test_partial_gaps_and_city_check_are_reported(analysis):
    results, _, _ = analysis
    assert results["street_sides"]["by_partial_gap"]["partial gap"]["l1"]["segments"] == 1
    table = results["city_count_check"]["table_count_by_edge_sides"]
    assert [table[i][i] for i in range(3)] == [1, 1, 2]


def test_edge_matching_share(analysis):
    results, _, _ = analysis
    at_5m = results["edge_match"]["by_level"]
    # Of ten equal-length edges, six lie within 1 m of a tagged sidewalk (y = +-8 and 208).
    assert at_5m["l1"]["5"]["all"] == pytest.approx(60, abs=0.5)
    assert at_5m["l3"]["5"]["all"] == pytest.approx(80, abs=0.5)


def test_outputs_are_written(analysis, tmp_path):
    results, streets, rows = analysis
    completeness.write_outputs(tmp_path / "out", results, streets, rows, "test")
    saved = json.loads((tmp_path / "out" / "segments.geojson").read_text(encoding="utf-8"))
    assert saved["license"] == "ODbL-1.0"
    assert len(saved["features"]) == 4
    assert (tmp_path / "out" / "segments.csv").read_text(encoding="utf-8").startswith("id,")


# --- fetching and checksums ----------------------------------------------------------------------


def fake_server(rows, count=None, shuffle=False):
    def get(url, data=None):
        if url.endswith("/layer"):
            return json.dumps({"maxRecordCount": 2}).encode()
        if data.get("returnCountOnly"):
            return json.dumps({"count": len(rows) if count is None else count}).encode()
        after = int(data["where"].rsplit(">", 1)[1])
        page = [i for i in rows if i > after][:2]
        if shuffle:
            page = page[::-1]
        features = [{"properties": {"OBJECTID": i}, "geometry": None, "id": i} for i in page]
        return json.dumps({"features": features}).encode()

    return get


LAYER = {
    "id": "test-layer",
    "kind": "arcgis_layer",
    "url": "https://example.org/layer",
    "where": "1=1",
    "out_fields": ["OBJECTID"],
    "file": "features.geojsonl",
}


def test_layer_is_paged_completely_and_reproducibly(tmp_path):
    first = fetch.fetch(LAYER, tmp_path / "a", fake_server([1, 2, 5, 9, 10]))
    second = fetch.fetch(LAYER, tmp_path / "b", fake_server([1, 2, 5, 9, 10]))
    assert first == second
    saved = config.raw_path(tmp_path / "a", LAYER)
    assert len(saved.read_text(encoding="utf-8").splitlines()) == 5
    assert saved.with_name("features.geojsonl.fetch.json").is_file()


def test_existing_raw_file_is_never_downloaded_again(tmp_path):
    first = fetch.fetch(LAYER, tmp_path, fake_server([1]))

    def no_network(*_):
        raise AssertionError("should not download")

    assert fetch.fetch(LAYER, tmp_path, no_network) == first


@pytest.mark.parametrize(
    "server", [fake_server([1, 2], count=3), fake_server([1, 2], shuffle=True)]
)
def test_incomplete_or_unordered_layer_is_rejected(tmp_path, server):
    with pytest.raises(RuntimeError):
        fetch.fetch(LAYER, tmp_path, server)
    assert not config.raw_path(tmp_path, LAYER).exists()


def test_wrong_publisher_md5_removes_the_file(tmp_path):
    source = {
        "id": "f",
        "kind": "file",
        "url": "https://example.org/f",
        "md5_url": "https://example.org/f.md5",
        "file": "f.bin",
    }
    with pytest.raises(RuntimeError, match="MD5"):
        fetch.fetch(source, tmp_path, lambda url, data=None: b"0000  f.bin")
    assert not config.raw_path(tmp_path, source).exists()


def test_analysis_refuses_a_changed_raw_file(tmp_path):
    checksum = fetch.fetch(LAYER, tmp_path, fake_server([1]))
    wanted = {"streets": LAYER}
    assert completeness.verified_inputs(tmp_path, wanted, {"test-layer": checksum})
    with pytest.raises(SystemExit, match="does not match"):
        completeness.verified_inputs(tmp_path, wanted, {"test-layer": "0" * 64})
    with pytest.raises(SystemExit, match="not in"):
        completeness.verified_inputs(tmp_path, wanted, {})


def test_state_config_lists_the_four_sources():
    assert [s["id"] for s in config.sources(config.load_state("MN"))] == [
        "census-tiger-places-mn",
        "geofabrik-minnesota-osm",
        "minneapolis-street-centerline",
        "minneapolis-sidewalk-edges",
    ]
