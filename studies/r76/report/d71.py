# SPDX-License-Identifier: MIT
"""D71 local digital checks only. Run python3 -B d71.py PATH_TO_s71 with CadQuery."""
import csv
from itertools import combinations
from math import asin, degrees, sqrt
from pathlib import Path
import sys

import cadquery as cq

base = Path(sys.argv[1])
with (base / "out/native.csv").open(encoding="utf-8", newline="") as f:
    records = list(csv.DictReader(f))
models = {}
for fmt in ("D71.brep", "D71.step"):
    file = str(base / "exchange" / fmt)
    solids = (cq.Shape.importBrep(file).Solids() if fmt.endswith("brep")
              else cq.importers.importStep(file).solids().vals())
    rows = [r for r in records if r["format"] == fmt]
    assert len(solids) == len(rows) == 17
    parts = {}
    for solid, row in zip(solids, rows):
        assert solid.isValid() and row["valid"] == "1" and row["release"] == "0"
        assert max(abs(solid.Volume()-float(row[k])) for k in ("mm3", "read_mm3")) < 1e-5
        bb = solid.BoundingBox()
        bounds = (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)
        assert max(abs(v-float(row[k])) for k, v in zip("xyzXYZ", bounds)) < 1e-5
        parts[row["id"][4:]] = solid
    models[fmt] = parts
p, q = models.values()
assert len(p) == 17 and p.keys() == q.keys()
assert all(abs(p[k].Volume()-q[k].Volume()) < 1e-5 for k in p)
contacts = 0
for a, b in combinations(p.values(), 2):
    if a.distance(b) < 1e-6:
        contacts += 1
        assert abs(a.intersect(b).Volume()) < 1e-6
print(f"17 solids per format, inventory bounds and volumes agree. BREP 136 pairs, {contacts} contacts, zero positive overlaps.")

# Flat-to-flat margin differs from clearance to a hex vertex. Translate
# the nut and its screw axis together relative to a fixed seat in +Z.
for i in range(6):
    seat = p["comb" if i < 4 else "bezel"]
    nut = p["hex_" + str(i)] if i < 4 else p["capnut_" + str(i-4)]
    c = nut.Center()
    verts = [v for v in seat.Vertices() if abs(v.Y-nut.BoundingBox().ymax) < 1e-5
             and 3 < ((v.X-c.x)**2+(v.Z-c.z)**2)**.5 < 4]
    assert len(verts) == 6
    z_gap = max(v.Z for v in verts) - nut.BoundingBox().zmax
    x_gap = max(v.X for v in verts) - nut.BoundingBox().xmax
    assert abs(x_gap-.205) < 1e-6 and abs(z_gap-x_gap*sqrt(3)/2) < 1e-6
    assert seat.intersect(nut.translate((0, 0, .17))).Volume() < 1e-6
    assert seat.intersect(nut.translate((0, 0, .18))).Volume() > 1e-6
print(f"Six nut pockets, X/Z float {x_gap:.6f}/{z_gap:.6f} mm. +0.17 mm Z clears, +0.18 mm binds all six.")

# Hold both bolt axes fixed. Rotate the hatch in its plane around bolt 0.
lid, left, right = p["hatch"], p["capbolt_0"], p["capbolt_1"]
a, b = left.Center(), right.Center()
pitch = (a-b).Length
assert abs(pitch-46) < 1e-6
def radii(solid):
    return sorted({round(f._geomAdaptor().Radius(), 6)
                   for f in solid.Faces() if f.geomType() == "CYLINDER"})
shaft, head = radii(left)
hole, recess = radii(lid)[:2]
clear = min(hole-shaft, recess-head)
angle = degrees(2*asin(clear/(2*pitch)))
for deg in (.55, .58):
    moved = lid.rotate(a, a+cq.Vector(0, 1, 0), deg)
    volume = moved.intersect(right).Volume()
    assert (volume > 1e-6) == (deg > angle)
print(f"Hatch pitch {pitch:.2f} mm, radial gap {clear:.3f} mm. Tangency {angle:.6f} deg, 0.58 deg yields {volume:.6f} mm^3 overlap.")
print("Rigid perturbations only. Thread engagement, preload, installed access and service remain unverified.")
