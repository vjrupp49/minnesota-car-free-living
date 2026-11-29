"""Read sidewalk-related ways from an OpenStreetMap extract, and read sidewalk=* tags."""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import osmium

# Street classes whose sidewalk=* tags are read at level 2.
STREET_CLASSES = frozenset(
    "trunk trunk_link primary primary_link secondary secondary_link tertiary tertiary_link "
    "unclassified residential living_street service road busway".split()
)
HAS_SIDEWALK = frozenset({"yes"})


@dataclass
class OsmWays:
    """Coordinates are (longitude, latitude)."""

    sidewalks: list = field(default_factory=list)  # separately drawn, tagged footway=sidewalk
    untagged_footways: list = field(default_factory=list)  # highway=footway with no footway tag
    tagged_streets: list = field(default_factory=list)  # (coords, (left, right, side unknown))
    streets: int = 0  # all street ways read, tagged or not


def tag_sides(tags: dict) -> tuple[bool, bool, bool]:
    """(left, right, side not stated) from sidewalk tags, relative to the way's direction.

    "separate" means the sidewalk is drawn as its own way, so it is left to level 1 and adds nothing
    here. "no" and "none" add nothing.
    """
    value = tags.get("sidewalk")
    left = value in ("both", "left")
    right = value in ("both", "right")
    unknown = value == "yes"
    if tags.get("sidewalk:both") in HAS_SIDEWALK:
        left = right = True
    if tags.get("sidewalk:left") in HAS_SIDEWALK:
        left = True
    if tags.get("sidewalk:right") in HAS_SIDEWALK:
        right = True
    return left, right, unknown and not (left or right)


def classify(tags: dict) -> str | None:
    highway = tags.get("highway")
    if highway is None:
        return None
    if tags.get("footway") == "sidewalk":
        return "sidewalk"
    if highway == "footway" and "footway" not in tags:
        return "untagged_footway"
    if highway in STREET_CLASSES:
        return "street"
    return None


def read_ways(path: Path, bbox: tuple[float, float, float, float]) -> OsmWays:
    """Ways with at least one point inside bbox = (min lon, min lat, max lon, max lat)."""
    min_lon, min_lat, max_lon, max_lat = bbox
    result = OsmWays()
    processor = osmium.FileProcessor(str(path)).with_locations()
    for obj in processor:
        if not obj.is_way() or "highway" not in obj.tags:
            continue
        tags = {tag.k: tag.v for tag in obj.tags}
        kind = classify(tags)
        if kind is None:
            continue
        coords = np.array(
            [(n.location.lon, n.location.lat) for n in obj.nodes if n.location.valid()]
        )
        if len(coords) < 2:
            continue
        inside = (
            (coords[:, 0] >= min_lon)
            & (coords[:, 0] <= max_lon)
            & (coords[:, 1] >= min_lat)
            & (coords[:, 1] <= max_lat)
        )
        if not inside.any():
            continue
        if kind == "sidewalk":
            result.sidewalks.append(coords)
        elif kind == "untagged_footway":
            result.untagged_footways.append(coords)
        else:
            result.streets += 1
            sides = tag_sides(tags)
            if any(sides):
                result.tagged_streets.append((coords, sides))
    return result
