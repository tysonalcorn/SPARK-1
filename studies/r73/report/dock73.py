# SPDX-License-Identifier: MIT
"""Run python3 -B dock73.py path/to/ee73 with CadQuery 2.7. Local study, mm."""
from hashlib import sha256
from math import asin, degrees, hypot
from pathlib import Path
import sys

import cadquery as cq


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, digest, count):
    check(sha256(path.read_bytes()).hexdigest() == digest, path.name)
    solids = cq.importers.importStep(str(path)).solids().vals()
    check(len(solids) == count and all(q.isValid() for q in solids), "readback")
    return solids


def overlap(a, b):
    return sum(abs(q.Volume()) for q in a.intersect(b).Solids())


def main(folder):
    parts = read(folder/"dock.step",
                 "87bac063055dee92ff6be125f875b75bb982adf47113b1066667cfd5d09cef4a", 36)
    tools = read(folder/"dock_tools.step",
                 "e16b0cd1368251b492cb1a309ad0ff24c1ba280b246a54b8b5cc2dbe71d84133", 4)
    # Ordered as in the pinned exchange. Check the fastener pattern.
    deck, studs, nuts = parts[0], parts[27:35:2], parts[28:35:2]
    check(sorted((round(s.Center().x), round(s.Center().y)) for s in studs)
          == [(-168, 188), (-168, 258), (9, 188), (9, 258)], "stud centres")
    for nut, tool in zip(nuts, tools):
        check(tool.distance(nut) < 1e-5 and
              abs(tool.BoundingBox().zmax-nut.BoundingBox().zmin) < 1e-5, "nut face")
        check(all(overlap(tool, s) < 1e-5 for s in parts), "tool approach")
    print("36 dock solids, 4 sockets reach nut faces with zero axial engagement modeled.")

    def hits(q):
        return sum(overlap(q, s) > 1e-5 for s in studs)

    check([hits(deck.translate((x, 0, 0))) for x in (0, .2, .21)] == [0, 0, 4], "offset")
    # The 3.4 mm holes about 3 mm studs allow 0.2 mm radial movement.
    # Rotate the plate around the pattern centroid while still on the studs.
    limit = degrees(2*asin(.2/(2*hypot(88.5, 35))))
    for sign in (-1, 1):
        down = deck.translate((0, 0, -3))
        check([hits(down.rotate((-79.5, 223, 0), (-79.5, 223, 1), sign*a))
               for a in (.12, .13)] == [0, 4], "yaw before release")
        # The study's tilted orientation evaluated at two lowering depths.
        tilt = deck.rotate((-80, 220, 300), (-80, 221, 300), sign*2)
        check([hits(tilt.translate((0, 0, -d))) for d in (10, 12)] == [2, 0], "tilt")
    print(f"Twist threshold {limit:.5f} deg. At 3 mm drop, +/-0.13 deg hits all four studs.")
    print("At +/-2 deg tilt, 10 mm drop hits two studs, 12 mm drop clears them.")

    # Exclude both mating gauges and the pigtail. Neither cables nor friction
    # are positive side restraints. The two cases are solid boxes, so each
    # elongated box represents its entire continuous lateral sweep.
    for i, volume in [(2, 113886), (3, 92440.94415)]:
        b = parts[i].BoundingBox()
        check(abs(parts[i].Volume()-volume) < .001
              and abs(b.xlen*b.ylen*b.zlen-volume) < .001, "case envelope")
        sweep = cq.Solid.makeBox(b.xlen+300, b.ylen, b.zlen, (b.xmin-150, b.ymin, b.zmin))
        check(all(overlap(sweep, p) < 1e-5 for j, p in enumerate(parts)
                  if j not in (i, 4, 5, 6)), "local side escape")
    print("Each bare case can sweep +/-150 mm through local straps without positive-volume overlap.")
    print("No geometric side lock shown. Host, hand access, compliance and physical retention excluded.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
