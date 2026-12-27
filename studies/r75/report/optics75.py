# SPDX-License-Identifier: MIT
"""L52 offline replay. Run python3 -B optics75.py PATH_TO_l52"""
import csv
from itertools import product
from math import asin, atan, degrees, radians, tan
from pathlib import Path
import sys


def read(name):
    with (Path(sys.argv[1]) / (name + "52.csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert all(r["release"] == "0" for r in rows)
    return rows


def check(r, **values):
    assert all(abs(v - float(r[k])) < 1e-9 for k, v in values.items())


q = range(-10, 11)
e = (-11.75, -11, -10, 0, 10, 11, 11.75)
target = set(product(q, q, (0, 45, 90)))
extra = set(product(e, e, (0, 45, 90))) - target
center = {(0, 0, d) for d in range(91)} - target
data = read("states")
poses = {(float(r["azimuth"]), float(r["elevation"]), int(r["shutter"])): r for r in data}
assert len(data) == len(poses) == 1541
for stage, keys in (("target", target), ("extra", extra), ("shutter", center)):
    assert keys == {k for k, r in poses.items() if r["stage"] == stage}
hits = {k for k, r in poses.items() if int(r["new_positive"])}
assert hits == {(13,0,0), (-13,0,0), (0,13,0), (0,-13,0), (0,0,-3), (0,0,93)}
print("1323 target, 120 extra, 88 centered shutter poses. Off-axis shutter sampled only at 0/45/90 deg.")
print("New overlaps at +/-13 deg on either axis and -3/93 deg shutter. New-pair counts alone cannot clear corners.")

# Inferred 9 mm pin arm and tilt lever half-span + 2 mm.
pins = {}
for r in read("pins"):
    pin, hole, shift, add = map(float, (r["pin"], r["hole"], r["shift"], r["extra"]))
    gap = (hole-pin)/2
    net = gap-shift-add
    check(r, radial=gap, net=net, one_way_deg=degrees(asin(gap/9)))
    pins[r["case"], shift, add] = round(net, 9)
assert len(pins) == 40
print(f"Minimum pin clearance case at 0.050 mm shift plus 0.005 mm gives {pins['pinMin',.05,.005]:+.3f} mm.")

j = {}
for r in read("aligned"):
    radius = (float(r["bore"]) - float(r["shaft"]))/2
    half = float(r["span"])/2
    offset, tilt, add = map(float, (r["offset"], r["tilt"], r["extra"]))
    free = radius-offset-add
    net = free-(half+2)*tan(radians(tilt))
    check(r, radial=radius, net=net, angle_slack_deg=degrees(atan(radius/half)))
    j[r["axis"], r["case"], tilt] = (net, degrees(atan(free/(half+2))))
assert len(j) == 48
for case in ("cad", "select_low"):
    gap, limit = j["EL", case, .02]
    print(f"Elevation {case} at 0.020 deg with 0.010 + 0.005 mm offset. Gap {gap:+.6f} mm, tangency {limit:.6f} deg.")

ray = read("shutter")
groups = {(int(r["blade"]), float(r["rad"]), float(r["bearing"]), int(r["elevation"])) for r in ray}
assert len(ray) == len(groups) == 180
assert groups == set(product((0,45,85,90), (0,2.85,5.7), (-52.5,-40,0,40,52.5), (-35,0,35)))
for blade in (0,45,85,90):
    subset = [r for r in ray if int(r["blade"]) == blade]
    assert sum(int(r["n"]) for r in subset) == 2175
    assert sum(int(r["blade_hits"]) for r in subset) == {0:0,45:809,85:2175,90:2175}[blade]
rings = {}
for r in read("disc"):
    assert int(r["total"]) == 360
    rings[int(r["shutter"]), float(r["radius"])] = 360-int(r["blocked"])
assert len(rings) == 20 and (rings[85,6], rings[85,7], rings[90,7]) == (0,36,0)
print("Blade hits per 2175 rays through radius 5.7 mm at 0/45/85/90 deg are 0/809/2175/2175.")
print("Separate 7 mm ring has 36/360 unblocked at 85 deg, zero at 90. No continuous sweep or optical privacy proof.")
