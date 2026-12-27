"""EE74 local fit replay. Run python3 -B carrier74.py PATH_TO_ee74 with CadQuery 2."""
import cmath
import csv
import hashlib
import math
import sys
from pathlib import Path

import cadquery as cq

root = Path(sys.argv[1])
for name, digest in (
    ("module.step", "517a01ca42ad49d932403ee099d17e8c766bd4825d664eca0a1c4bfece0413f9"),
    ("tables/mount.csv", "9a8f11f8dc6ad9cb205dfe1009dae369e7b1a19d8b56f5f03a60259c75e87bb5"),
):
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
parts = cq.importers.importStep(str(root / "module.step")).solids().vals()
assert len(parts) == 32 and all(s.isValid() for s in parts)
posts, rings, screws, shell = parts[1:5], parts[5:13], parts[13:17], parts[-1]
centers = [complex(s.Center().x, s.Center().y) for s in screws]
mid = sum(centers) / len(centers)


def radii(s):
    return sorted({round(f._geomAdaptor().Radius(), 5) for f in s.Faces()
                   if f.geomType() == "CYLINDER"})


assert all(radii(s) == [1.6, 4.5] for s in rings)
assert all(radii(s) == [1.5, 2.75] for s in screws) and 2.6 in radii(shell)
assert all(abs(s.BoundingBox().zmax - p.BoundingBox().zmin - 5.9) < 1e-6
           for s, p in zip(screws, posts))

# Reconstruct the tabulated radial budgets. The 0.15 mm allowance, 2.6 mm
# tilt depth, 1.075 mm gap and 1.505 mm land budgets are study assumptions.
with (root / "tables/mount.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
fits = {}
for row in rows:
    x, y, yaw, tilt = [float(row[k]) for k in ("X", "Y", "yaw", "tilt")]
    rot = cmath.exp(1j * math.radians(yaw)) - 1
    offset = max(abs(complex(x, y) + rot * (p - mid)) for p in centers)
    offset += .15 + 2.6 * math.tan(math.radians(abs(tilt)))
    values = offset, 1.075 - offset, 1.505 - offset
    for k, v in zip(("offset", "shank_gap", "washer_min_land"), values):
        assert abs(float(row[k]) - v) < 1e-7
    fits[x, y, yaw, tilt] = values
assert len(fits) == len(rows) == 81
worst, gap, land = max(fits.values())
print(f"32 solids, 81 radial cases. Worst offset {worst:.6f} mm, gap {gap:.6f}, land {land:.6f}. Nominal post overlap 5.9 mm.")


def hits(moving, fixed):
    volumes = [moving.intersect(s).Volume() for s in fixed]
    return sum(v > 1e-6 for v in volumes), sum(volumes)


for dx, expected in ((.21, 0), (1.10, 0), (1.11, 4)):
    n, vol = hits(shell.translate((dx, 0, 0)), screws)
    assert n == expected
    print(f"Shell X +{dx:.2f} mm, {n}/4 shank clashes, {vol:.6f} mm^3. Tangency counts clear.")

# Conditional counterexample if washers move with the shell instead of
# floating to center on the screws. No washer retention assumed in CAD.
jam = sum(r.translate((.21, 0, 0)).intersect(screws[i // 2]).Volume() > 1e-6
          for i, r in enumerate(rings))
assert jam == 8
print(f"Washers forced +0.21 mm relative to screws, {jam}/8 bind. Radial play 0.10 mm.")

# Independent local sample after screw and washer removal, fixed posts.
# Rotate about the Y line through the bolt pattern center at plate top.
z = shell.BoundingBox().zmax
tilted = shell.rotate((mid.real, 0, z), (mid.real, 1, z), 2)
for drop, expected in ((2, 2), (5, 0)):
    n, vol = hits(tilted.translate((0, 0, -drop)), posts)
    assert n == expected
    print(f"+2 deg pitch and {drop} mm drop, {n}/4 post clashes, {vol:.6f} mm^3.")
print("Local samples only. Full withdrawal, tool access, thread strength and retention unqualified.")
