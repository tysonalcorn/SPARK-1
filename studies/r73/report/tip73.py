# SPDX-License-Identifier: MIT
"""Run python3 -B tip73.py studies/s68 with CadQuery 2.7.

Local cable-handle alignment in mm. Two alternative hands, no moving
lead, host, measured pad law, slip protection or arm operating authority.
"""
import argparse
import csv
from hashlib import sha256
from itertools import product
from math import cos, radians, sin
from pathlib import Path

import cadquery as cq


def check(ok, note):
    if not ok:
        raise ValueError(note)


def pinned(path, digest):
    check(sha256(path.read_bytes()).hexdigest() == digest, path.name)
    return path


def compliance(flat, pad, err, angle, crush):
    # Ray/plane intersections from pad endpoints along jaw travel. The
    # grip is a centred extrusion wider than the pads, with no Y error.
    b = flat.BoundingBox()
    half = b.xlen/2
    thick = abs(flat.Center().z)
    good = 0
    for dz, dx, pitch in product((-err, 0, err), range(-2, 3), (-angle, 0, angle)):
        a = radians(pitch)
        c, s = cos(a), sin(a)
        valid = True
        for sign, edge in product((-1, 1), (-pad.xlen/2, pad.xlen/2)):
            # Upper and lower grip flats at signed distance from centre.
            z = (sign*thick - (edge-dx)*s)/c
            along = c*(edge-dx) - s*z
            compression = sign*(z+dz) - (thick-crush)
            valid &= abs(along) <= half+1e-7 and 0.05 <= compression <= 1
        good += valid
    return good


def hand(path, name, digest, pad_x):
    parts = cq.importers.importStep(str(pinned(path/"exchange"/name, digest))).solids().vals()
    check(len(parts) == 11 and all(p.isValid() for p in parts), "STEP readback")
    target, = [p for p in parts if abs(p.Volume()-19200) < 0.001]
    parts.remove(target)
    pads = [p for p in parts if abs(p.Center().x-pad_x) < 1e-5]
    check(len(pads) == 2, "opposed pads")
    flat, = [f for f in target.Faces() if f.normalAt().z > .99 and f.Area() > 400]
    p = pads[0].BoundingBox()
    check(abs(flat.Center().x-pad_x) < 1e-6 and flat.BoundingBox().ylen > p.ylen
          and abs(flat.Center().z-13) < 1e-6 and abs(pads[0].distance(pads[1])-26) < 1e-6
          and all(q.distance(target) < 1e-6 for q in pads), "nominal cable tangency")
    hard = [q for q in parts if q not in pads]
    conflicts = 0
    for dz, dx, pitch in product((-1, 0, 1), range(-2, 3), (-3, 0, 3)):
        obj = target.rotate((pad_x, 0, 0), (pad_x, 1, 0), pitch).translate((dx, 0, dz))
        common = sum(abs(s.Volume()) for q in hard for s in q.intersect(obj).Solids())
        conflicts += common > 1e-5
    scores = [compliance(flat, p, *trial) for trial in [(1, 3, 0), (1, 3, .5), (.1, 1, .5)]]
    print(f"{name} hard conflicts {conflicts}/45, compression passes {scores}/45"
          f" (zero, 0.5 per side, tighter registration). At 15 N per jaw {15/p.xlen/p.ylen:.5f} MPa.")
    # Nominal M4 bit approach. Pads remain on for this interference witness.
    screws = [q for q in parts if abs(q.Center().x-157.10913) < 1e-4]
    check(len(screws) == 4, "M4 gauges")
    for screw in screws:
        c = screw.Center()
        bit = cq.Solid.makeCylinder(1.9, 85, (screw.BoundingBox().xmax, c.y, c.z), (1, 0, 0))
        blocked = sum(s.Volume() for pad in pads for s in bit.intersect(pad).Solids())
        check(abs(blocked - .5*3.141592653589793*1.9**2*p.xlen) < 1e-4, "bit obstruction")
    print(f"Four axial driver paths obstructed by pads, {blocked:.3f} mm^3 each.")
    cap = max(parts, key=lambda q: q.Center().x)
    return conflicts, scores, cap


def main(path):
    a = hand(path, "face26.step",
             "30b24fbc919f5cf767809b0c8df6c0b3d10b6105054c9bf01521b9492d010fc9", 178)
    b = hand(path, "edge26.step",
             "7c691ca833b95262aab26684401ed4484804d00c14449a2ca81d31d71ca8446d", 181.5)
    check(a[:2] == (17, [0, 7, 33]) and b[:2] == (0, [0, 15, 45]), "grip grids")
    src = pinned(path/"out"/"alt_poses.csv",
                 "2ceef3cabf3eaade1f0c4b6efe7bff7095b3c2e4c930fcbbd3b0c13b9283ad28")
    with src.open(encoding="utf-8", newline="") as f:
        poses = list(csv.DictReader(f))
    mins = {k: min(float(r["gap"]) for r in poses if r["task"] == k) for k in ("cable", "tray")}
    check(mins == {"cable": 26, "tray": 24}, "tangent schedules")
    print("B minimum gaps cable 26 and tray 24. 0.5 mm squeeze per side requires 25 and 23.")
    # Reconstruct contact positions from absolute angles and the STEP cap.
    cap = b[2]
    tip_x = cap.BoundingBox().xmax
    tip_z = cap.Center().z - 13
    count = 0
    for r in poses:
        if r["stage"] not in ("touch", "free_handle_only", "return_handle_only"):
            continue
        s, f, w = [radians(float(r[k])) for k in ("S", "F", "W")]
        dx, dz = (tip_x, tip_z + float(r["gap"])/2) if r["stage"] == "touch" else (181.5, 0)
        x = -12.6 + 315*cos(s) + 305*cos(f) + dx*cos(w) - dz*sin(w)
        z = 930 + 315*sin(s) + 305*sin(f) + dx*sin(w) + dz*cos(w)
        check(abs(x-float(r["tool_x"])) + abs(z-float(r["tool_z"])) < 1e-5, "reach")
        count += 1
    check(count == 36, "reach count")
    demand = 1.5*(.08*(9.80665+.30)+5)
    print(f"Matched 12 button and 24 handle positions. Cable screen requires mu {demand/30:.5f}"
          f" at 15 N per jaw, deficit {demand-30*.25:.4f} N at mu 0.25.")
    print("Local geometry only. Grip, lead motion and release remain unproven.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s68", type=Path)
    main(parser.parse_args().s68)
