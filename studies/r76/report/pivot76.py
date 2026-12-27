# SPDX-License-Identifier: MIT
"""L53 local replay. Run python3 -B pivot76.py PATH_TO_l53 with CadQuery."""
import csv
from math import acos, pi, sqrt
from pathlib import Path
import sys

import cadquery as cq

root = Path(sys.argv[1])


def read(name):
    with (root / (name+"53.csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert all(r["release"] == "0" for r in rows)
    return rows


def radius(s):
    return min(f._geomAdaptor().Radius() for f in s.Faces() if f.geomType() == "CYLINDER")


def outside(bore, shaft, d):
    """Volume outside a round bore for a parallel offset over 4 mm."""
    b, a = bore/2, shaft/2
    if d <= b-a:
        return 0
    x = (a*a-b*b+d*d)/(2*d)
    lens = a*a*acos(x/a) + b*b*acos((d-x)/b) - d*sqrt(a*a-x*x)
    return 4*(pi*a*a-lens)


parts = cq.importers.importStep(str(root / "pivot53.step")).solids().vals()
assert len(parts) == 8 and all(s.isValid() for s in parts)
gauges = read("gauge")
for axis, i in (("AZ", 0), ("EL", 4)):
    a, b = parts[i], parts[i+2]
    line = b.Center()-a.Center()
    u = line.normalized()
    assert abs(line.Length-{"AZ":88, "EL":107}[axis]) < 1e-6
    # Bare bushings only. The through gauge replaces both journals.
    for row in (r for r in gauges if r["axis"] == axis):
        gauge = cq.Solid.makeCylinder(float(row["gauge"])/2, line.Length+10, a.Center()-u*5, u)
        volumes = [s.intersect(gauge).Volume() for s in (a, b)]
        assert abs(sum(volumes)-float(row["mm3"])) < 1e-6
        assert sum(v > 1e-6 for v in volumes) == int(row["hits"])
assert len(gauges) == 6
print("Eight valid solids. Both axes reproduce the gauge results. Diameter 3.075 mm is tangent, 3.090 overlaps both bushings.")

for bush, journal in zip(parts[::2], parts[1::2]):
    bore, shaft = 2*radius(bush), 2*radius(journal)
    assert abs(bore-3.075) < 1e-7 and abs(shaft-2.9775) < 1e-7
    assert abs(bush.distance(journal)-(bore-shaft)/2) < 1e-7
    for d in (.051, .060):
        moved = journal.translate((d, 0, 0))
        assert abs(bush.intersect(moved).Volume()-outside(bore, shaft, d)) < 1e-6
print(f"Nominal radial gap {(bore-shaft)/2:.5f} mm. +X 0.051/0.060 mm overlaps {outside(bore,shaft,.051):.6f}/{outside(bore,shaft,.060):.6f} mm^3 per pair.")

play, seizure = read("play"), read("seize")
assert len(play) == 212 and len(seizure) == 16
assert sum(float(r["r"]) == .051 and int(r["hits"]) == 0 for r in play) == 208
assert sum(float(r["r"]) == .060 and int(r["hits"]) == 4 for r in play) == 4
# Comparison only. Volumes alone cannot identify a unique tolerance pair.
alternate = outside(3.080, 2.975, .060)
assert all(float(r["r"]) == .060 and abs(float(r["mm3"])-alternate) < 1e-6 for r in seizure)
print(f"208 clear 0.051 mm play samples and 16 seizure volumes near {alternate:.6f} mm^3 fit a wider 3.080/2.975 example.")
print("Do not transfer play clearance to the nominal STEP. Local rigid offsets only, no service or motion approval.")
