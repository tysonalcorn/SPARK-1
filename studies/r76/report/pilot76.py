# SPDX-License-Identifier: MIT
"""Digital pilot audit in mm. Run python3 -B pilot76.py G76/studies/g76/out G77/studies/g77/out"""
import csv
from itertools import product
from math import acos, atan, degrees, hypot, pi, radians, sqrt, tan
from pathlib import Path
import sys


def rows(i, name):
    with (Path(sys.argv[i]) / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    assert all(r["release"] == "0" for r in data)
    return data


def check(r, **values):
    assert all(abs(float(r[k]) - v) < 5.1e-8 for k, v in values.items())


axes = {r["part"]: r for r in rows(2, "pin_axis")}
corners = ("LF", "RF", "LB", "RB")
for c in corners:
    a, b = (axes[c + "_pin" + str(i)] for i in range(2))
    assert a["pocket"] == "round 6.05" and b["pocket"] == "slot 6.53 x 6.05 along X"
    assert float(b["x"]) - float(a["x"]) == 78 and a["z"] == b["z"]
    for r in (a, b):
        check(r, frame_depth=5, seat=4.5, projection=5.5, motor_min=6, motor_max=6.02, pin_model=5.995)
        assert r["actual_xy"] == "unverified" and r["retention"] == "HOLD"

# Frame-side engagement and pocket error. The longitudinal slot does not
# increase transverse float. The motor-side mating holes are both round.
bad = 0
limits = rows(1, "pin_limits")
for r in limits:
    pin, bore, length, e, axial, deg = (float(r[k]) for k in
        ("pin", "housing", "overall", "opposed", "axial_error", "angle"))
    enter = length - 5.5 + axial
    gap = (6.05-pin)/2 - 2*e - enter*tan(radians(deg))
    check(r, enter=enter, seat_spare=5-enter, radial_at_housing=(bore-pin)/2,
          round_spare=gap, slot_z_spare=gap, slot_x_spare=gap+.24)
    assert gap+.24 > 0 and r["slip_lock"] == "unsupported"
    bad += gap < 0
assert (bad, len(limits)) == (250, 486)
print("Frame round and slot Z bind in 250/486 cases. Slot X clears all. Eight axes lack verified position and retention.")

budget = {}
for r in rows(2, "pin_budget"):
    bore, pin = float(r["bore"]), float(r["pin"])
    g = (bore-pin)/2
    check(r, radial=g, maximum_equal_bore_pitch_difference=2*g,
          slack_at_0p10_pitch_challenge=2*g-.1, frame_round_float=(6.05-pin)/2,
          frame_slot_X_float=(6.53-pin)/2, angle_pure_deg_at_5p5=degrees(atan(g/5.5)))
    budget[bore, pin] = g
assert set(budget) == set(product((6,6.02), (5.982,5.995,6)))
assert 2*max(budget.values()) < .1
g = budget[6,5.995]
print(f"Fixed pilots, equal motor bores. Nominal 6.000/5.995 pitch float {2*g:.4f} mm, best {2*max(budget.values()):.4f}. All fail 0.10 mm challenge.")
print(f"With relative X and Z each 0.002 mm, nominal radial residual {g-hypot(.002,.002):+.6f} mm even at zero tilt.")

# Independent cylindrical overlap from the part of the pin cross section
# outside the motor bore. The two extreme gauges project 5.75 mm.
def intrusion(a, b, d):
    if d <= b-a+1e-10:
        return 0
    x = (a*a - b*b + d*d)/(2*d)
    return pi*a*a - a*a*acos(x/a) - b*b*acos((d-x)/b) + d*sqrt(a*a-x*x)


errors = rows(1, "frame_pin_error")
for r in errors:
    pin = {"minimum":5.982, "frozen":5.995, "maximum":6}[r["gauge"]]
    radial, d = budget[6,pin], float(r["dx"])
    v = intrusion(pin/2, 3, d)*(5.5 if pin == 5.995 else 5.75)
    check(r, radial_nominal=radial, slack_after=radial-d)
    assert abs(v-float(r["overlap"])) < 1e-6 and int(r["hit"]) == (v > 0)
path = rows(1, "frame_pin_path")
assert len(errors) == 120 and sum(int(r["hit"]) for r in errors) == 72
assert len(path) == 264 and all(float(r["housing_overlap"]) == 0 for r in path)
assert sum(float(r["clearance"]) == 0 for r in path) == 48
print("Motor interface 72/120 offset clashes vs 0/264 aligned path clashes, including 48 zero gaps.")
print("Require measured paired bore pattern, tilt, projection and positive pin capture. No fit or service release.")
