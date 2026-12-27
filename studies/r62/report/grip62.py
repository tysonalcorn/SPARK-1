# SPDX-License-Identifier: MIT
"""Independent R62 bounds. Run python3 grip62.py <directory containing G59 results/>."""
from csv import DictReader
from hashlib import sha256
from io import StringIO
from itertools import product
from math import hypot, sqrt
from pathlib import Path
from sys import argv
from zipfile import ZipFile

root = Path(argv[1])

def table(name, digest):
    filename = "results/" + name + ".csv"
    if root.is_dir():
        data = (root / filename).read_bytes()
    else:
        with ZipFile(root) as archive:
            data = archive.read("studies/g59/" + filename)
    if sha256(data).hexdigest() != digest:
        raise ValueError(name + ".csv does not match frozen G59")
    return list(DictReader(StringIO(data.decode("utf-8"))))

tag = "six_core70_V2"
states = table("states", "fe4bf6b08b9a6d9749166c738903545bdd613d7c38a6daa58b09a35feafc80cc")
paired = table("paired", "fc58d4a4ba47d94208784d16d13759ca36aaa4ddc302bbd665b6797798a7cee8")
state, = [u for u in states if u["tag"] == tag]
mass, x, y, z = (float(state[p]) for p in ("kg", "x", "y", "z"))
# G59 CONTACT and BRAKING. Distance in mm, forces in N, torques in N m.
r, half, mid, track, gap = 75., 187., -11., 231., 31.75
slope, sf, floor, secondary = .02, 1.5, .60, 6.8
s = hypot(1., slope)
weight = mass * 9.80665 / s
poses = list(product((-24, 0, 24), (-24, 0, 24), (-2, 0, 2)))
def right_load(dy):
    return weight * (track - y - dy) / (2 * track)

def flat():
    # Left side remains intact. Contrast an open brake with lost supports.
    d = slope + .05 * s
    ok = [0, 0, 0]
    support = [[], []]
    for dx, dy, twist in poses:
        v = right_load(dy)
        X = x + dx + z * d - mid
        diff = (X * v - twist * 1000) / half
        for j, center in enumerate((0., v / 3, 200.)):
            rear = (v - center - diff) / 2
            front = v - rear - center
            ok[j] += min(front, rear) >= 5 and (rear + center) * .20 >= d * v * sf
        # Limiting edge connects surviving right station to front left.
        for j in (0, 1):
            span = half * (1 + j)
            margin = (span * (y + dy + track) - 2 * track * (X + half * j))
            support[j].append(margin / hypot(span, 2 * track))
    print(f"Planar 2% downhill at 0.05g, RF brake open, right grip 0.20: {ok} /27 (4, 6 thirds, 6 fixed 200 N)")
    print("RF vs RF+RC support absent, minimum polygon margin (mm):",
          " / ".join(f"{min(q):.4f}" for q in support))

def first_drop(h):
    # Last point before the downstream floor takes load. If q < gap the second
    # surface is its leading corner. Solve both circle constraints analytically.
    q = sqrt(h * (2 * r - h))
    if q < gap:
        q = gap / 2 + h * sqrt((r / hypot(h, gap)) ** 2 - .25)
    c = sqrt(1 - (q / r) ** 2)
    return q, c

def descend(h, direction, decel):
    q, c = first_drop(h)
    k, drop = q / (r * c), r * (1 - c)
    need = slope + decel * s
    limits = []
    for dx, dy, twist in poses:
        v = right_load(dy)
        # Minimum possible right leading reaction at the highest center load.
        a = direction * (x - mid) + dx + (z - r) * drop / (2 * half)
        arm = a + need * z - 1000 * twist / v
        free = max(0., arm / (half - q))  # rear reaction cannot be negative
        frac = max(free, (arm + half * (1 - .55)) / (2 * half - q))
        # No right lead torque. Ignore remaining torque caps, enforce floor grip.
        mu = sf * (need + k * frac) / (1 - frac)
        # All three right brakes available. Relax all tire friction constraints.
        torque = sf * v * (need + k * frac) * (r / 1000) / (2 + 1 / c)
        mu_free = sf * (need + k * free) / (1 - free)
        torque_free = sf * v * (need + k * free) * (r / 1000) / (2 + 1 / c)
        limits.append((mu, torque, mu_free, torque_free))
    matches = [p for p in paired if p["tag"] == tag and p["road"] == "low"
               and float(p["h"]) == -h and int(p["dr"]) == direction]
    ref = matches[0]["variable"] if decel == .05 else "-"
    grip, brake, mg, bt = zip(*limits)
    print(f"{direction:+d} {h:5.2f} {decel:.3f} {ref:>2} {sum(v > floor for v in grip):2d} "
          f"{sum(v > secondary for v in brake):2d} {sum(v > floor for v in mg):2d} "
          f"{sum(v > secondary for v in bt):2d} {grip[13]:.4f} {brake[13]:.4f} "
          f"{max(grip):.4f} {max(brake):.4f} {sum(v > sf * floor for v in mg):2d} "
          f"{sum(v > sf * secondary for v in bt):2d}")

print(f"G59 {tag}, {mass:.6f} kg. Calculations only.")
flat()
for h in (6.35, 12.70):
    q, c = first_drop(h)
    print(f"Step down {h:.2f} mm, departure run {q:.4f} mm, axle drop {r*(1-c):.4f} mm")
print("dr  drop     g  A  B  C B* C* mu_nom T_nom  mu_max T_max  B0 C0")
for h, d, dec in product((6.35, 12.70), (1, -1), (.05, .035)):
    descend(h, d, dec)
print("A G59 adjustable-drive passes /27. B lead brake open, C all 6.8 Nm only: minimum failures /27.")
print("B* and C* remove the center fraction ceiling and allow zero rear load. Values at right retain ceiling.")
print("B0 and C0 additionally remove the 1.5 reserve to distinguish force shortfall from lost margin.")
print("mu = B required floor grip. T = C required per-brake rating in Nm. A pass is inconclusive.")
