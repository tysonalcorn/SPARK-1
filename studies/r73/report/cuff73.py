# SPDX-License-Identifier: MIT
"""Run python3 -B cuff73.py studies/s68/cuff with CadQuery 2.7. Local CAD only."""
import csv
from hashlib import sha256
from itertools import combinations
from math import cos, sin, radians
from pathlib import Path
import sys

import cadquery as cq


def check(ok, label):
    if not ok:
        raise ValueError(label)


def vol(shape):
    return sum(abs(s.Volume()) for s in shape.Solids())


def cylinders(shape):
    return sorted((round(f._geomAdaptor().Cylinder().Radius(), 6),
                   round(f.BoundingBox().zmin, 5), round(f.BoundingBox().zmax, 5))
                  for f in shape.Faces() if f.geomType() == "CYLINDER")


def main(root):
    step, table = root/"exchange/cuff.step", root/"out/parts.csv"
    check(sha256(step.read_bytes()).hexdigest() ==
          "e038e05bcf92e40bb58da1bbaf370746f623413636174a9321b4ab4a84124568", "STEP")
    check(sha256(table.read_bytes()).hexdigest() ==
          "1f225699a442d43e38b2c3d433a96e7a2eae3ee5a848db4eae34ff8799754357", "parts")
    with table.open(encoding="utf-8") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: float(r["mm3"]))
    solids = sorted(cq.importers.importStep(str(step)).solids().vals(), key=vol)
    check(len(rows) == len(solids) == 6 and all(q.isValid() for q in solids), "validity")
    a = radians(-113)
    shift = (12.6-315*cos(a), 0, -930-315*sin(a))
    local = [q.translate(shift).rotate((0, 0, 0), (0, 1, 0), 12) for q in solids]
    mass = 0
    for q, row in zip(local, rows):
        check(abs(vol(q)-float(row["mm3"])) < 1e-4 and row["release"] == "0", "volume")
        mass += vol(q)*float(row["density_g_cm3"])/1000
    check(all(vol(p.intersect(q)) < 1e-5 for p, q in combinations(local, 2)), "pair overlap")

    def barrel(radius):
        return cq.Solid.makeCylinder(radius, 88.02, (0, -313.01, 0), (0, 1, 0))

    annulus = barrel(50).cut(barrel(41.39))
    check(all(vol(q.cut(annulus)) < 1e-5 for q in local), "annular containment")
    print(f"6 valid solids inside radii 41.39 to 50 mm, 15 clear pairs, {mass:.3f} g proxy.")
    screws, key, shell = local[:2], local[-2], local[-1]
    inner, outer = [r for r, _, _ in cylinders(key) if r > 10]
    bores = [r for r, _, _ in cylinders(shell) if r < 2]
    check(bores == [1.45, 1.45] and [r for r, _, _ in cylinders(key)][:2] == [1.25]*2,
          "bore radii")
    for screw in screws:
        (r, tip, seat), (_, bottom, _) = cylinders(screw)
        check(r == 1.25 and seat == bottom == 48.3 and screw.distance(shell) < 1e-5
              and screw.distance(key) < 1e-5 and abs(outer-tip-4) < 1e-5
              and abs(tip-inner-.9) < 1e-5, "nominal seating")
        # Shift screw with its key axially relative to sleeve only, not the
        # entire cuff relative to the arm. This is a local registration test.
        for sign in (-1, 1):
            def overlap(d):
                return vol(screw.translate((0, sign*d, 0)).intersect(shell))
            check(overlap(.19) < 1e-5 and overlap(.21) > .001, "bore interference")
    print("Two M2.5 gauges, 4.0 mm axial engagement, 0.9 mm inner reserve, 0.20 mm radial play.")
    print("Both screw envelopes clear at +/-0.19 mm relative shift and clash at +/-0.21 mm.")
    print("Excludes host, thread lead, fastener strength, tolerances and independent retention.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
