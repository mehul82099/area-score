#!/usr/bin/env python3
"""area-score - one scorecard format for the areas you are comparing to live in.

Rate each area 1 to 5 on the same six things, give the things you care about
more weight, and get a ranked scorecard plus the dimension that actually
decides it. No dependencies, no network, no map data, no clock reads.
"""

from __future__ import annotations

import argparse
import sys

DIMENSIONS = ("noise", "water", "power", "transport", "safety", "green")
LOW, HIGH = 1, 5


class UserError(Exception):
    """Something the person running the tool can fix."""


def parse_score(text, what):
    value = (text or "").strip()
    if not value.isdigit() or not LOW <= int(value) <= HIGH:
        raise UserError("error: %s needs a whole number from %d to %d, got %r" % (what, LOW, HIGH, text))
    return int(value)


def parse_area(spec):
    """NAME:noise=4,water=3,power=5,transport=2,safety=4,green=3"""
    name, _, rest = spec.partition(":")
    name = name.strip()
    if not name:
        raise UserError("error: an area needs a name, got %r" % spec)
    if not rest:
        raise UserError("error: area %r has no scores after the colon" % name)
    scores = {}
    for part in rest.split(","):
        part = part.strip()
        if not part:
            continue
        key, _, value = part.partition("=")
        key = key.strip().lower()
        if key not in DIMENSIONS:
            raise UserError(
                "error: area %r has an unknown dimension %r (use %s)" % (name, key, ", ".join(DIMENSIONS))
            )
        if key in scores:
            raise UserError("error: area %r scores %r twice" % (name, key))
        scores[key] = parse_score(value, "%s %s" % (name, key))
    missing = [key for key in DIMENSIONS if key not in scores]
    if missing:
        raise UserError(
            "error: area %r is missing %s (every area needs all six, or the comparison is not like for like)"
            % (name, ", ".join(missing))
        )
    return {"name": name, "scores": scores}


def parse_weight(spec):
    key, _, value = spec.partition("=")
    key = key.strip().lower()
    if key not in DIMENSIONS:
        raise UserError("error: --weight %r is not one of %s" % (key, ", ".join(DIMENSIONS)))
    if not value.strip().isdigit() or int(value) <= 0:
        raise UserError("error: --weight %r needs a whole number above zero" % spec)
    return key, int(value)


def weighted(area, weights):
    total = 0
    weight_sum = 0
    for key in DIMENSIONS:
        weight = weights.get(key, 1)
        total += area["scores"][key] * weight
        weight_sum += weight
    return total / float(weight_sum)


def build_report(areas, weights):
    ranked = sorted(areas, key=lambda area: (-weighted(area, weights), area["name"]))
    lines = ["%d areas, weighted score out of %d, best first" % (len(ranked), HIGH)]
    for area in ranked:
        detail = " ".join("%s %d" % (key, area["scores"][key]) for key in DIMENSIONS)
        lines.append("  %-18s %.2f  %s" % (area["name"][:18], weighted(area, weights), detail))
    best, worst = ranked[0], ranked[-1]
    gap = weighted(best, weights) - weighted(worst, weights)
    widest = max(DIMENSIONS, key=lambda key: abs(best["scores"][key] - worst["scores"][key]))
    lines.append(
        "best %s %.2f, worst %s %.2f, %.2f apart"
        % (best["name"], weighted(best, weights), worst["name"], weighted(worst, weights), gap)
    )
    lines.append(
        "the widest gap between them is %s (%d against %d)"
        % (widest, best["scores"][widest], worst["scores"][widest])
    )
    return lines


def build_parser():
    parser = argparse.ArgumentParser(
        prog="area-score",
        description="One scorecard format for the areas you are comparing to live in.",
    )
    parser.add_argument(
        "--area",
        action="append",
        default=[],
        metavar="NAME:noise=4,water=3,power=5,transport=2,safety=4,green=3",
        help="one area with all six scores, each 1 to 5",
    )
    parser.add_argument(
        "--weight",
        action="append",
        default=[],
        metavar="DIMENSION=N",
        help="how much a dimension counts, default 1 for each",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.area:
        parser.print_help(sys.stderr)
        return 2
    try:
        areas = [parse_area(spec) for spec in args.area]
        names = [area["name"] for area in areas]
        if len(set(names)) != len(names):
            raise UserError("error: the same area name is listed twice")
        weights = {}
        for spec in args.weight:
            key, value = parse_weight(spec)
            weights[key] = value
        for line in build_report(areas, weights):
            print(line)
    except UserError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
