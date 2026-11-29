"""Which sides of a street have a sidewalk line nearby? All coordinates are in metres.

Method: walk along the street, and at regular checks cast a short ray to the left and another to the
right, at right angles to the street. A side is "hit" at that check if its ray crosses a sidewalk.
"""

import numpy as np
import shapely


class Segments:
    """Many lines broken into two-point pieces and indexed, so lookups are fast and exact."""

    def __init__(self, lines: list[np.ndarray]):
        """lines: a list of (n, 2) coordinate arrays."""
        starts, ends, owners = [], [], []
        for owner, coords in enumerate(lines):
            if len(coords) < 2:
                continue
            starts.append(coords[:-1])
            ends.append(coords[1:])
            owners.append(np.full(len(coords) - 1, owner))
        if starts:
            start, end = np.concatenate(starts), np.concatenate(ends)
            self.owner = np.concatenate(owners)
        else:
            start, end = np.empty((0, 2)), np.empty((0, 2))
            self.owner = np.empty(0, dtype=int)
        self.geometry = (
            shapely.linestrings(np.stack([start, end], axis=1)) if len(start) else np.empty(0)
        )
        delta = end - start
        length = np.hypot(delta[:, 0], delta[:, 1])
        self.direction = delta / np.where(length == 0, 1, length)[:, None]
        self.tree = shapely.STRtree(self.geometry)


def sample_line(coords: np.ndarray, spacing: float, trim: float) -> tuple[np.ndarray, np.ndarray]:
    """Evenly spaced checks along a line, leaving out `trim` metres at each end.

    Returns (points, unit direction of travel at each point). A line too short to have anything left
    after trimming gets a single check at its middle.
    """
    delta = np.diff(coords, axis=0)
    steps = np.hypot(delta[:, 0], delta[:, 1])
    keep = steps > 0
    if not keep.any():
        return np.empty((0, 2)), np.empty((0, 2))
    starts, delta, steps = coords[:-1][keep], delta[keep], steps[keep]
    along = np.concatenate([[0.0], np.cumsum(steps)])
    length = along[-1]

    usable = length - 2 * trim
    if usable <= 0:
        at = np.array([length / 2])
    else:
        count = int(round(usable / spacing)) + 1
        at = np.linspace(trim, length - trim, count) if count > 1 else np.array([length / 2])

    index = np.clip(np.searchsorted(along, at, side="right") - 1, 0, len(steps) - 1)
    unit = delta[index] / steps[index][:, None]
    points = starts[index] + unit * (at - along[index])[:, None]
    return points, unit


def side_hits(points: np.ndarray, unit: np.ndarray, targets: Segments, reach: float) -> np.ndarray:
    """A (checks, 2) true/false array: is a target within `reach` on the left, on the right?"""
    hits = np.zeros((len(points), 2), dtype=bool)
    if not len(points) or not len(targets.geometry):
        return hits
    left = np.column_stack([-unit[:, 1], unit[:, 0]])
    for column, normal in enumerate((left, -left)):
        rays = shapely.linestrings(np.stack([points, points + normal * reach], axis=1))
        ray_index, _ = targets.tree.query(rays, predicate="intersects")
        hits[ray_index, column] = True
    return hits


def count_sides(hits: np.ndarray, min_share: float) -> tuple[int, bool, bool]:
    """(number of sides, left counts, right counts) from the checks along one segment."""
    if not len(hits):
        return 0, False, False
    share = hits.mean(axis=0)
    left, right = bool(share[0] >= min_share), bool(share[1] >= min_share)
    return int(left) + int(right), left, right
