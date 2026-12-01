"""Sensitivity checks on the sidewalk completeness headline. Nothing here changes the headline.

The headline (pipeline.sidewalks.completeness, ADR-0004) is computed with the approved settings.
This module reruns the same measure with one thing changed at a time, and reports the result next to
the baseline, so a reader can see how firm the grade is:

  * the side rule: a side counts if 50% of its checks find a sidewalk (headline), or 90%. When the
    city's sides are themselves derived from its sidewalk lines (St. Paul, and Minneapolis in the
    calibration), the 90% can apply to OSM sides only, or to OSM and derived city sides together.
  * each exclusion rule that is about route type or status (interstate, retired or out of service,
    ramp, alley; for Minneapolis interstate, ramp, nonexistent) switched off alone, and all off. A
    street whose rule is off is scored like any other street. Rules about the boundary or missing
    geometry are structural and are never varied.
  * the reach (20, 25, 30 m), crossed with all of the above.

Every street is scored once with all route and status rules off; a variant is then a subset of
those streets and a count of sides from the stored checks, so the results are exact, not
approximations. Only totals are written: no per-street output (the St. Paul street layer has no
stated terms). Results go to <data_root>/processed/sidewalk_completeness_sensitivity/<area>/.

Run with: uv run python -m pipeline.sidewalks.sensitivity --state MN --area st_paul
"""

import argparse
import json
import sys
from importlib.metadata import version

from pipeline.sidewalks import completeness as c

# (label, share of checks an OSM side needs, share the derived city sides need; None = headline's)
SIDE_RULES = (
    ("50% of checks (headline rule)", None, None),
    ("90% of checks, OSM sides only", 0.9, None),
    ("90% of checks, OSM and derived city sides", 0.9, 0.9),
)


def rule_names(street_spec: dict) -> list[str]:
    """The route-type and status rules the city's street spec defines, in the order applied."""
    return [
        *street_spec["excluded_street_types"],
        *street_spec.get("excluded_statuses", {}),
        *street_spec.get("excluded_name_patterns", {}),
    ]


def exclusion_variants(rules: list[str]) -> list[tuple[str, frozenset]]:
    """(label, the rules switched off): baseline, each rule off alone, all off."""
    return [
        ("all rules on (baseline)", frozenset()),
        *((f"{rule} rule off", frozenset({rule})) for rule in rules),
        ("all rules off", frozenset(rules)),
    ]


def keep_when_off(off: frozenset):
    """A street is scored if every rule that matches it is switched off."""
    return lambda street, _row: street["rules"] <= off


def cell(streets, rows, keep, city_key, a_threshold, b_threshold) -> dict:
    result = c.summarize(streets, rows, "l1", keep, city_key)
    coverage = result["coverage_pct"]
    return {
        "coverage_pct": coverage,
        "margin_to_grade_a_points": None if coverage is None else coverage - a_threshold,
        "grade": c.grade(coverage, a_threshold, b_threshold),
        "segments": result["segments"],
        "street_km": result["street_km"],
        "city_side_km": result["city_side_km"],
        "covered_side_km": result["covered_side_km"],
    }


def rule_effects(streets, rows, rules: list[str]) -> dict:
    """What each rule leaves out, among the segments inside the boundary, scored as if it were off.

    A segment that matches several rules is counted under each of them; "only_this_rule" counts the
    ones it alone leaves out, which is what switching that rule off adds.
    """
    effects = {}
    for rule in rules:
        for label, keep in (
            ("matching", lambda s, r, n=rule: n in s["rules"]),
            ("only_this_rule", lambda s, r, n=rule: s["rules"] == {n}),
        ):
            if not any(keep(s, r) for s, r in zip(streets, rows, strict=True)):
                effects.setdefault(rule, {})[label] = {"segments": 0}
                continue
            result = c.summarize(streets, rows, "l1", keep)
            effects.setdefault(rule, {})[label] = {
                key: result[key]
                for key in (
                    "segments",
                    "street_km",
                    "city_side_km",
                    "covered_side_km",
                    "coverage_pct",
                )
            }
    return effects


def run(area_config: dict, settings: dict, paths: dict) -> dict:
    spec = area_config["street_inventory"]
    rules = rule_names(spec)
    sides = settings["street_sides"]
    headline_share = sides["min_side_share"]
    a_threshold = settings["grade_a_threshold_pct"]
    b_threshold = settings["grade_b_threshold_pct"]

    # Every route and status rule off, so that every variant is a subset of what is scored here.
    inputs = c.prepare(area_config, settings, paths, disabled_rules=frozenset(rules))
    streets, owner, targets = inputs["streets"], inputs["owner"], inputs["targets"]
    derived = inputs["derived"]
    reaches = sorted(set(sides["reach_sensitivity_m"]) | {sides["reach_m"]})

    cells = []
    rows_by_cell = {}
    for reach in reaches:
        hits, unknown = c.find_hits(
            inputs["points"],
            inputs["units"],
            targets,
            inputs["tagged"],
            inputs["tags"],
            settings,
            reach,
        )
        for rule_label, osm_share, city_share in SIDE_RULES:
            share = headline_share if osm_share is None else osm_share
            # "OSM sides only" keeps the city's sides at the headline rule; "both" moves them too.
            city = headline_share if city_share is None else city_share
            rows = c.count_rows(len(streets), owner, hits, unknown, share, city)
            rows_by_cell[reach, rule_label] = rows
            # A city with a recorded count and edge lines (Minneapolis): the derived-sides reading
            # is the calibration, from its edge lines. Otherwise the city's sides are as recorded
            # or as derived above, and one reading covers both.
            if not derived and city_share is not None:
                city_key = "city_edge_sides"
            else:
                city_key = None
            if not derived and city_share is not None:
                note = (
                    "city sides derived from the city's edge lines (calibration, not the headline)"
                )
            elif not derived:
                note = "city sides as recorded"
            else:
                note = f"city sides derived at {city:.0%} of checks"
            for exclusion_label, off in exclusion_variants(rules):
                cells.append(
                    {
                        "reach_m": reach,
                        "side_rule": rule_label,
                        "city_sides": note,
                        "exclusions": exclusion_label,
                        "rules_off": sorted(off),
                        **cell(
                            streets,
                            rows,
                            keep_when_off(off),
                            city_key,
                            a_threshold,
                            b_threshold,
                        ),
                    }
                )

    headline_reach = sides["reach_m"]
    base_rows = rows_by_cell[headline_reach, SIDE_RULES[0][0]]
    at_headline_reach = [x for x in cells if x["reach_m"] == headline_reach]
    all_coverage = [x["coverage_pct"] for x in cells]
    reach_coverage = [x["coverage_pct"] for x in at_headline_reach]

    def extreme(items, pick):
        best = pick(items, key=lambda x: x["coverage_pct"])
        return {
            k: best[k]
            for k in (
                "coverage_pct",
                "margin_to_grade_a_points",
                "grade",
                "reach_m",
                "side_rule",
                "exclusions",
            )
        }

    return {
        "note": (
            "Sensitivity checks; the headline is unchanged. Totals only, no per-street output. "
            "Every variant changes one thing from the approved settings, or crosses them."
        ),
        "city_sides": "derived from the city's lines" if derived else "recorded count",
        "rules": rules,
        "headline_reach_m": headline_reach,
        "cells": cells,
        "rule_effects_inside_boundary": rule_effects(streets, base_rows, rules),
        "excluded_for_structural_reasons": inputs["dropped"],
        "range": {
            "all_cells": {
                "cells": len(cells),
                "lowest": extreme(cells, min),
                "highest": extreme(cells, max),
                "grades": sorted({x["grade"] for x in cells}),
            },
            "at_headline_reach_only": {
                "cells": len(at_headline_reach),
                "lowest": extreme(at_headline_reach, min),
                "highest": extreme(at_headline_reach, max),
                "grades": sorted({x["grade"] for x in at_headline_reach}),
            },
            "cells_reaching_grade_a": [
                {k: x[k] for k in ("coverage_pct", "reach_m", "side_rule", "exclusions")}
                for x in cells
                if x["grade"] == "A"
            ],
        },
        "unrounded_check": {
            "lowest_all": min(all_coverage),
            "lowest_at_headline_reach": min(reach_coverage),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True)
    parser.add_argument("--area", required=True, help="a block under sidewalk_layers")
    args = parser.parse_args()

    area_config, settings, root, wanted, recorded, paths = c.gather_inputs(args.state, args.area)
    results = {
        "state": args.state,
        "area": args.area,
        "inputs": {
            name: {"id": s["id"], "sha256": recorded[s["id"]]} for name, s in wanted.items()
        },
        "versions": {p: version(p) for p in ("numpy", "osmium", "pyproj", "pyshp", "shapely")},
        **run(area_config, settings, paths),
        "settings": settings,
    }
    folder = root / "processed" / "sidewalk_completeness_sensitivity" / args.area
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in results.items() if k != "cells"}, indent=2))
    print(f"\nwritten to {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
