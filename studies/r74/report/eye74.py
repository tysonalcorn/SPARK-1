"""Independent L51 gaze and shutter sampling audit. Argument is the L51 study folder."""
import csv
from itertools import product
from math import sqrt
from pathlib import Path
import sys


def rows(name):
    with (Path(sys.argv[1]) / (name + "51.csv")).open(newline="") as source:
        data = list(csv.DictReader(source))
    assert all(r["release"] == "0" for r in data)
    return data


states, witness, face = map(rows, ("states", "witness", "face"))
axes = range(-10, 11)
target = set(product(axes, axes, (0, 45, 90)))
extra = {(0, 0, d) for d in range(91)} - target
nominal = target | extra
over = {(12, 0, 0), (-12, 0, 0), (0, 12, 0), (0, -12, 0), (0, 0, -3), (0, 0, 93)}
poses = {(int(r["azimuth"]), int(r["elevation"]), int(r["shutter"])): r for r in states}
assert len(poses) == len(states) and poses.keys() == nominal | over
for stage, expected in (("target", target), ("shutter", extra), ("negative", over)):
    assert {k for k, r in poses.items() if r["stage"] == stage} == expected
    assert all(int(poses[k]["new_positive"]) == int(k in over) for k in expected)
total = len(axes)**2 * 91
print(f"{len(target)} target + {len(extra)} center-only poses, zero reported new overlaps.")
print(f"Full one-degree product {total}, {total-len(nominal)} unsampled. Off-center shutter step 45 deg.")

# Compare the linkage outputs on both axes independently of shutter command.
horn = {a: float(poses[a, 0, 0]["azHorn"]) for a in axes}
assert all((float(poses[k]["azHorn"]), float(poses[k]["elHorn"])) ==
           (horn[k[0]], horn[-k[1]]) for k in nominal)
steps = [horn[a+1] - horn[a] for a in range(-10, 10)]
assert min(steps) > 0
print(f"Horn range {horn[-10]:.4f} to {horn[10]:.4f} deg. Per gaze degree {min(steps):.4f} to {max(steps):.4f} deg.")

events = {(int(r["az"]), int(r["el"]), int(r["shutter"])): float(r["mm3"])
          for r in witness if float(r["mm3"]) > 0}
assert events.keys() == over
assert all(abs(events[k] - .43510205) < 1e-7 for k in over if k[2] == 0)
print(f"Overlap at +/-12 deg on either axis 0.435102 mm^3. Shutter -3 and 93 deg {events[0,0,-3]:.6f} and {events[0,0,93]:.6f} mm^3.")
print("Failures 2 and 3 deg past targets respectively are upper bounds on overtravel, not safe tolerances.")

# Euclidean clearance can fall by at most the sum of independent rigid
# translations. This illustrative budget excludes rotation and deformation.
grid = set(product((-10, 0, 10), repeat=2))
pairs = {(r["part"], r["other"]) for r in face}
assert len(face) == 108 and len(pairs) == 12
assert all(r["translation"] == "0 0 0" and r["shutter"] == "0" for r in face)
assert {((r["part"], r["other"]), (int(r["yaw"]), int(r["pitch"]))) for r in face} == set(product(pairs, grid))
nearest = min(face, key=lambda r: float(r["distance"]))
gap = float(nearest["distance"])
assert nearest["part"] == "H9_GV_opal" and nearest["other"] == "H9_GL_guard_PC"
print(f"Opal to guard minimum {gap:.6f} mm among 12 pairs at nine gaze points, shutter 0 only.")
assert 2 * sqrt(3) * .817 < gap
print("Independent XYZ translations up to 0.817 mm per axis per part preserve positive gaps at these samples alone.")
print("Table replay only. No continuous sweep, measured tolerances, optical privacy or motion approval.")
