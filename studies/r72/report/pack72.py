# SPDX-License-Identifier: MIT
"""Offline EE72 auxiliary cartridge checks. Run python pack72.py path/to/ee72

CadQuery 2.7.0, millimetres. Uses only cold.step and support.step.
Local rigid witnesses only. No body, retention strength, fall simulation,
handling procedure, electrical qualification or permission to build.
"""
import argparse
import hashlib
from math import asin, atan, degrees, hypot
from pathlib import Path

import cadquery as cq


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, digest, count):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, path.name)
    parts = cq.importers.importStep(str(path)).solids().vals()
    require(len(parts) == count and all(p.isValid() for p in parts), "STEP readback")
    return parts


def common(part, gauge):
    return sum(abs(s.Volume()) for s in part.intersect(gauge).Solids())


def main(path):
    load = read(path / "cold.step",
                "59528c3729cae8c568f1d98508040e48eb58bdbe674c8b2366955c50389acee0", 10)
    rig = read(path / "support.step",
               "c65c2e92efa924819227a636ceac298aff6e3d90827f4dcb0ffadd136c9f7b7e", 21)
    # Identify by volume to avoid dependence on STEP import order.
    def find(parts, volume):
        return sorted([s for s in parts if abs(s.Volume()-volume) < 0.01],
                      key=lambda s: s.Center().x)

    pan, = find(load, 176726.018)
    bars = find(load, 28544.957)
    toe, = find(rig, 12507.142)
    skid, = find(rig, 115766.659)
    abut = find(rig, 12646.343)
    guides = find(rig, 5951.75)
    runners = find(rig, 31542.260)
    require((len(bars), len(abut), len(guides), len(runners)) == (2, 2, 4, 2), "roles")
    require(abs(pan.distance(toe)-2) < 1e-5 and
            abs(common(pan.translate((0, 2.05, 0)), toe)-4.8) < 1e-4, "toe")
    # Separate received pose. Temporary toe and its screws excluded.
    received = pan.translate((0, 190, 0))
    require(abs(received.distance(skid)-1.25) < 1e-5 and
            all(abs(received.distance(s)-1) < 1e-5 for s in abut), "receipt")
    print("STEP 10 + 21 solids. Toe gap 2 mm. At +190 mm, end gap 1 mm, skid gap 1.25 mm")

    # Hypothetical loss of either runner at receipt, without change to the
    # opposite guide. Prescribe roll about the surviving bed's inner edge.
    # The near bar corner advances 103 sin(a) + 1 - cos(a) toward the guide.
    # The bottom plane drops 84 tan(a) at the far edge of the backup skid.
    guide_deg = degrees(atan(1/103) + asin(0.5/hypot(103, 1)))
    skid_deg = degrees(atan(1.25/84))
    require(0.83 < guide_deg < 0.84 < skid_deg < 0.86, "order")
    for sign, bed, guide, end in [(1, runners[0], guides[1], abut[1]),
                                   (-1, runners[1], guides[2], abut[0])]:
        bb = bed.BoundingBox()
        x = bb.xmax if sign == 1 else bb.xmin

        def roll(q, angle):
            return q.rotate((x, 0, bb.zmax), (x, 1, bb.zmax), sign*angle)

        rails = [p.translate((0, 190, 0)) for p in bars]
        require(all(roll(p, 0.83).distance(guide) > 0.007 for p in rails), "before")
        hits = [common(roll(p, 0.84), guide) for p in rails]
        gap = roll(received, 0.84).distance(skid)
        require(all(abs(h-0.163934) < 0.001 for h in hits) and 0.018 < gap < 0.019
                and common(roll(received, 0.86), skid) > 0.38, "roll")
        print(f"Pivot X {x:.0f}, roll {sign*0.84:+.2f} deg, each bar {min(hits):.6f} mm^3,"
              f" skid still clear {gap:.6f} mm")
        # Independent yaw perturbation, both runners present, no roll.
        def yaw(angle):
            return received.rotate((-72, 411.5, 0), (-72, 411.5, 1), sign*angle)

        clash = common(yaw(0.9), end)
        require(yaw(0.8).distance(end) > 0.045 and abs(clash-0.350598) < 0.001, "yaw")
        print(f"Yaw {sign*0.9:+.1f} deg, pan/end overlap {clash:.6f} mm^3")
    print(f"Roll contact predictions, guide {guide_deg:.5f} deg before skid {skid_deg:.5f} deg.")
    print("Check guide loading and independent capture. Rigid comparison only.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ee72", type=Path)
    main(parser.parse_args().ee72)
