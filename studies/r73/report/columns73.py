# SPDX-License-Identifier: MIT
"""R73 independent L50 parked interface and idealized column screen. Digital only."""
import csv
import math as m
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

root = Path(sys.argv[1])


def rows(name):
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(error, tol=1e-5):
    if not abs(error) < tol:
        raise ValueError(f"Unexpected difference {error}")


def faces(body, radius):
    for face in body.Faces():
        if face.geomType() == "CYLINDER":
            cyl = BRepAdaptor_Surface(face.wrapped).Cylinder()
            if abs(cyl.Radius() - radius) < 1e-6:
                x, y, _ = cyl.Location().Coord()
                check(abs(cyl.Axis().Direction().Z()) - 1)
                box = face.BoundingBox()
                yield complex(x, y), box.zmin, box.zmax


def one(body, radius):
    result, = faces(body, radius)
    return result


record = rows("park50.csv")
solids = cq.importers.importStep(str(root / "park50.step")).val().Solids()
if len(record) != 19 or len(solids) != 19 or not all(q.isValid() for q in solids):
    raise ValueError("Invalid parked set")
parts = {}
for row, solid in zip(record, solids):
    check(m.dist(solid.Center().toTuple(), [float(row[k]) for k in "xyz"]))
    check(solid.Volume() - float(row["mm3"]))
    parts[row["id"]] = solid

plate = parts["foot50"]
base = plate.BoundingBox()
thickness = base.zlen
points = []
errors = []
for i in range(6):
    col = parts[f"column{i}"]
    low, high = sorted(faces(col, 2), key=lambda a: a[1])
    points.append(low[0])
    length = col.BoundingBox().zlen
    flat = col.BoundingBox().ylen
    check(flat - 7)
    check(length - 90)
    check(low[1] - base.zmax)
    check(high[2] - low[1] - length)
    check(high[2] - high[1] - 12)
    check(high[0] - low[0])
    for item, shank, hole, cap, radius in [
        (f"stationM4_{i}", 2, 2.25, 3.5, 30),
        (f"base_M6_{i}", 3, 3.4, 5, 59),
    ]:
        z, bottom, top = one(parts[item], shank)
        head, a, b = one(parts[item], cap)
        bores = list(faces(plate, hole))
        check(len(bores) - 6)
        axis, start, end = min(bores, key=lambda k: abs(k[0]-z))
        errors.extend([abs(z-axis), abs(head-z), abs(abs(axis)-radius)])
        check(start - base.zmin)
        check(end - base.zmax)
        check(top-bottom-16)
        if shank == 2:
            errors.append(abs(low[0]-z))
            check(b-base.zmin)
            reach, spare = top-low[1], low[2]-top
            check(reach-9.3)
            check(spare-2.7)
        else:
            check(a-base.zmax)
            projection = base.zmin-bottom
            check(projection-9.3)
check(max(errors))
print(f"19 valid solids, plate {thickness:.3f} mm, six stations, axis/radius errors <0.00001 mm")
print(f"M4 reach {reach:.3f} mm, blind spare {spare:.3f} mm, M6 projection {projection:.3f} mm")
print("Thread envelopes only. No upper fasteners or M6 receiving members in this set.")
print("Plate radial play M4/M6 0.25/0.40 mm, ideal pure clocking limits " +
      "/".join(f"{m.degrees(2*m.asin(play/(2*r))):.3f}" for play,r in ((.25,30),(.4,59)))+" deg")

# Combined L50 challenge, N and N mm. Rigid disks, equal axial stiffness,
# arbitrary moment direction. Center the remaining supports for a 2x2 solve.
P = 220.41889406700298
M = 48306.69088558905 + 255.04313677595525 * length


def peak(active):
    n = len(active)
    c = sum(active)/n
    pts = [z-c for z in active]
    xx = sum(z.real**2 for z in pts)
    yy = sum(z.imag**2 for z in pts)
    xy = sum(z.real*z.imag for z in pts)
    det = xx*yy - xy**2
    worst = 0
    for z in pts:
        u = (yy*z.real - xy*z.imag)/det
        v = (xx*z.imag - xy*z.real)/det
        bias = P*(1/n - u*c.real - v*c.imag)
        worst = max(worst, abs(bias) + M*m.hypot(u,v))
    return worst


# Conservative round 7/4 annulus over full length, E in N/mm^2.
inertia = m.pi*(flat**4-4**4)/64
pinned = m.pi**2*69000*inertia/length**2
free = pinned/4
print(f"Euler ideal K2/K1 {free:.3f}/{pinned:.3f} N")
checked = 0
for row in rows("columns50.csv"):
    if row["event"] != "combined":
        continue
    lost = int(row["missing"])
    factor = float(row["mult"])
    demands = [factor*peak([z for i,z in enumerate(points) if i not in missing])
               for missing in combinations(range(6),lost)]
    check(demands[0]-float(row["peak"]), .001)
    check(float(row["bucklingFree"])-free, .001)
    check(float(row["bucklingPinned"])-pinned, .001)
    checked += 1
    print(f"{factor:g}x lost {lost} peak {max(demands):.3f} N, "
          f"K2 exceedances {sum(q>free for q in demands)}/{len(demands)}, "
          f"least margin {free-max(demands):+.3f} N")
check(checked-6)
print("Absolute reactions under ideal stiffness. End restraint and compression capacity unqualified.")
