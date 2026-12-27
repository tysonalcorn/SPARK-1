# SPDX-License-Identifier: MIT
"""EE76 local lip replay. Run python3 -B pull76.py PATH_TO_ee76 with CadQuery."""
import csv
from itertools import product
from pathlib import Path
import sys

import cadquery as cq

root = Path(sys.argv[1])
solids = cq.importers.importStep(str(root / "shoulders.step")).solids().vals()
assert len(solids) == 2 and all(s.isValid() for s in solids)
with (root / "tables" / "shoulder.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
cases = {(r["link"], float(r["shift"]), float(r["stroke"])): r for r in rows}
shifts = (-.25, -.2, -.1, 0, .1, .2, .25)
strokes = (0, .05, .1, .2, .3, 3, 7, 12, 16)
assert len(rows) == 126 and set(cases) == set(product("JU", shifts, strokes))
assert all(r["release"] == "0" and float(r["original_probe_mm3"]) == 0 for r in rows)

for name, solid in zip("JU", sorted(solids, key=lambda s: s.Center().x)):
    # The two narrow downward lands are the new inward projections.
    lips = [f for f in solid.Faces() if f.normalAt().z < -.999 and f.BoundingBox().xlen < 1]
    assert len(lips) == 2
    a, b = sorted((f.BoundingBox() for f in lips), key=lambda box: box.xmin)
    assert abs(a.zmin-b.zmin) < 1e-6 and abs(a.xlen-b.xlen) < 1e-6
    area = sum(f.Area() for f in lips)
    # Local comparison slab across the opening, 0.10 mm below the lands.
    # The gap is the last initial clear sample. The slab is not connector
    # geometry. Its 4 mm depth only permits comparison early in the stroke.
    slab = cq.Solid.makeBox(b.xmax-a.xmin, a.ylen, 4, (a.xmin, a.ymin, a.zmin-4.1))
    volumes = {}
    for dz in (0, .05, .1, .11, .2, .3, 3):
        volume = solid.translate((0, 0, -dz)).intersect(slab).Volume()
        volumes[dz] = volume
        if dz != .11:
            assert abs(volume-float(cases[name,0,dz]["static_socket_probe_mm3"])) < 1e-6
    assert abs(volumes[.11] - area*.01) < 1e-6
    for x, dz in product(shifts, strokes):
        r = cases[name,x,dz]
        assert abs(a.xlen-float(r["ledge_mm"])) < 1e-6
        assert abs(.18-abs(x)-float(r["min_gap"])) < 1e-6
    print(f"{name} lands {a.xlen:.3f} mm wide, total {area:.4f} mm^2. Local probe overlap at 0.11/3 mm withdrawal {volumes[.11]:.6f}/{volumes[3]:.6f} mm^3.")

# Report the separate study screens without inferring unseen receptacle geometry.
for x in (-.2, .2):
    r = cases["U",x,0]
    assert float(r["shell_mm3"]) == 0 and int(r["fixed_hit"]) and float(r["min_gap"]) == -.02
assert sum(int(r["fixed_hit"]) for r in rows) == 40
assert sum(float(r["static_socket_probe_mm3"]) > 0 for r in rows) == 77
print("Table only. 40/126 fixed hits, 77/126 lip probe overlaps. At seated U +/-0.20 mm the shell clears but the fixed screen fails by 0.02 mm.")
print("The added lands introduce early interference against a stationary probe. A clear endpoint cannot prove withdrawal or release.")
