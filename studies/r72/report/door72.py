# SPDX-License-Identifier: MIT
"""R72 independent S67 contact replay. Run python door72.py studies/s67/exchange

Requires CadQuery (checked with 2.7.0). Only the two original STEP files below
are used. Distances are mm, volumes mm^3. Witnesses of rigid overlap do not
predict forces. No host, cuff sweep, egress or operational qualification here.
"""
import argparse
import hashlib
from math import acos, asin, atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path

import cadquery as cq


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, digest, count):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, path.name)
    parts = cq.importers.importStep(str(path)).solids().vals()
    require(len(parts) == count and all(s.isValid() for s in parts), "STEP readback")
    return parts


def common(parts, gauge):
    return sum(abs(s.Volume()) for part in parts for s in part.intersect(gauge).Solids())


def main(path):
    wide = read(path / "tip_roller.step",
                "08937dc7fa4c26ff01abae5689160850a1bb73ffe0e03a40240e8735a7d6081c", 9)
    scene = read(path / "tip_contact.step",
                 "a11671af91f68929fe46ee51ebe2e5f4b4326cac4c2929717adf8e95c96278dc", 11)
    target = max(scene, key=lambda s: s.Volume())
    scene.remove(target)
    # The narrow tip's supplied 30 degree inspection face is reused as a
    # local plane gauge at the wide roller. Both have the same nominal axis.
    pivot = (84, 0, 0)
    radius = 15
    require(abs(target.Volume() - 68*340*70) < 0.001, "wrong target")
    for parts in (wide, scene):
        require(min(p.distance(target) for p in parts) < 1e-5
                and common(parts, target) < 1e-5, "30 degree tangency")

    def face(angle, depth=0.0):
        a = radians(angle)
        return target.rotate(pivot, (84, 0, 1), angle-30).translate(
            (-depth*cos(a), -depth*sin(a), 0))

    # Plate corner relative to the axle is (-35, -49.5). Its projected
    # advance at negative skew reaches radius at this obliquity.
    limit = degrees(atan2(35, 49.5) + asin(radius/hypot(35, 49.5)))
    plate = min(wide, key=lambda p: p.BoundingBox().xmin)
    hit = common([plate], face(-50))
    require(common(wide, face(-limit+0.1)) < 1e-5
            and common([plate], face(-limit-0.1)) > 0.001 and hit > 0.1, "plate")
    print(f"STEP solids 9 and 10 + gauge. Plate onset {-limit:.4f} deg, -50 deg {hit:.3f} mm^3")

    # S67 trial 914.4_1_930_12882, n=151. The axle is 105 behind the
    # hinge plane and 373.44 along the leaf at release. Project these
    # offsets into the closing normal and subtract the retreat projection.
    # 10 mm bar return in 0.5 s, 15 deg in 60 s, 300 mm/s^2 from rest.
    skew = 110 - 71.23517017262725
    t = 0.092
    turn = radians(t * 15/60)
    angle = skew - degrees(turn)
    depth = 20*t + 105*(1-cos(turn)) + 373.44*sin(turn) - 150*t*t*cos(radians(angle))
    volume = common(wide, face(angle, depth))
    # Independent circular-segment integral across the 30 mm wide tread.
    x = radius-depth
    segment = 30*(radius**2*acos(x/radius) - x*sqrt(radius**2-x*x))
    require(common(wide, face(skew)) < 1e-5 and abs(depth-0.999662) < 1e-5
            and abs(volume-segment) < 0.01, "return")
    print(f"Delayed return at 92 ms, intrusion {depth:.6f} mm, common {volume:.3f} mm^3")

    # Separate +30 degree lever trial, pitch 45 degrees, diameter 25.
    # Correct recentering uses the common normal of two skew cylinders.
    u = cq.Vector(1/sqrt(8), sqrt(3)/2, -1/sqrt(8))
    n = u.cross(cq.Vector(0, 0, 1)).normalized()

    def lever(normal):
        start = cq.Vector(*pivot) + normal * (radius+12.5) - u * 80
        return cq.Solid.makeCylinder(12.5, 120, start, u)

    aligned = lever(n)
    off = common(wide, lever(cq.Vector(1, 0, 0)))
    require(min(p.distance(aligned) for p in wide) < 1e-5
            and common(wide, aligned) < 1e-5 and abs(off-184.18) < 0.05, "lever")
    print(f"Lever recentered tangent, uncorrected common {off:.3f} mm^3. Detached research only.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exchange", type=Path)
    main(parser.parse_args().exchange)
