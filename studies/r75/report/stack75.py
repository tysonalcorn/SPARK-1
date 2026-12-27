# SPDX-License-Identifier: MIT
"""G75 dimensional screen, mm. Usage: python3 -B stack75.py PATH_TO_G75/out"""
import csv
from itertools import product
from math import atan, degrees, hypot, radians, tan
from pathlib import Path
import sys


def read(name):
    with (Path(sys.argv[1]) / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(row, **predictions):
    assert row["release"] == "0"
    for field, value in predictions.items():
        assert abs(float(row[field]) - value) <= 5.01e-8, (field, row, value)


# Nominal M6x70 and 6.35 angle. Nut height changes exposed thread,
# but the nut seat to stud tip distance is independent of nut height.
cases = {}
for r in read("washer_stack.csv"):
    w, n, s = map(float, (r["washer"], r["nut"], r["local_span"]))
    key = r["station"], int(r["index"]), w, n, s
    assert key not in cases
    depth = 70 - 6.35 - s - w
    check(r, projection=depth-n, depth_past_start=depth,
          excess_over_11=depth-11, min_useful_thread=depth)
    cases[key] = depth
spans = (49.911, 50.8, 51.689)
assert cases.keys() == set(product(("LF", "RF", "LB", "RB"), range(6),
                                   (1.4, 1.6, 1.8), (4.7, 5, 6), spans))
over = [sum(d > 11 and k[-1] == s for k, d in cases.items()) for s in spans]
assert over == [216, 216, 0]
nom = cases["LF", 0, 1.6, 5, 50.8]
print(f"24 bolts x 27 cases. Seat to tip exceeds 11 mm in {sum(over)}/{len(cases)}, counts by increasing span {over}.")
print(f"Nominal {nom:.3f} mm, {nom-5:.3f} mm beyond 5 mm nut. Depth range {min(cases.values()):.3f} to {max(cases.values()):.3f} mm.")
print("Nine unique span/washer depths. A shorter nut cannot recover socket passage.")

# Independent one-axis limit. Lateral error and slope act in the same
# direction. Use the table's zero-error gaps as dimensional assumptions.
pilots = {}
for r in read("pilots.csv"):
    e, a = float(r["opposed_each"]), float(r["angle_deg"])
    assert (e, a) not in pilots
    tip = 2*e + 4.5*tan(radians(a))
    z = .0275 - tip
    check(r, tip=tip, round_transverse_gap=z, slotted_z_gap=z,
          slotted_x_gap=.2675-tip)
    pilots[e, a] = z
assert pilots.keys() == set(product((0, .01, .025, .05), (0, .05, .1, .25)))
limit = degrees(atan((.0275 - 2*.01)/4.5))
print(f"Round and slot Z lose clearance in {sum(v < 0 for v in pilots.values())}/16. Slot X clears all 16.")
print(f"Opposed 0.010 mm each at 0.10 deg gives {pilots[.01,.1]:+.6f} mm. Tangency at {limit:.6f} deg.")
# Additional sensitivity only if independent coordinate bounds apply.
radial = .0275 - hypot(.020, .020)
print(f"If opposed 0.010 mm applies per axis in X and Z, round gap at zero tilt is {radial:+.6f} mm.")
print("Check true position, usable thread and socket bore before housing blocks counterhold. No hardware release.")
