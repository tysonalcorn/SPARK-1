# SPDX-License-Identifier: MIT
"""Independent G66 B static equilibrium and fault screening. No hardware operation."""
import csv
import math
import sys
from collections import Counter
from pathlib import Path


def read(name):
    with (Path(sys.argv[1]) / (name + ".csv")).open(newline="", encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    if not data or any(r["release"] != "0" for r in data):
        raise ValueError(name)
    return data


def check(x, ref):
    if not math.isclose(x, float(ref), abs_tol=1e-5):
        raise ValueError((x, ref))


g, scale = 9.80665, math.hypot(1, .02)
positions = ("LF", "RF", "LB", "RB")
sx, sy = (1, 1, -1, -1), (1, -1, 1, -1)
a, b, k = 187, 241.5, 180  # half-wheelbase, half-track and vertical stiffness
body = {r["case_mass"]: tuple(float(r[c]) for c in ("kg", "x", "y", "z"))
        for r in read("mass") if (r["case"], r["pose"], r["head"]) == ("B", "park", "high")}


def reactions(W, x, y, z, wheel, fault):
    # Project the compliant rectangular support onto heave, pitch and roll.
    # Increase the gap at any excluded corner to solve zero reaction there.
    gaps = [0.] * 4
    gaps[wheel] = {"damage3": 3, "damage12": 12}.get(fault, 0)
    def project():
        def slope(h, signs, cg):
            return (W * cg + k * h * sum(i * j for i, j in zip(signs, gaps))) / (4*k*h*h - W*z)
        p, q = slope(a, sx, x + 11), slope(b, sy, y)
        center = (W + k * sum(gaps)) / 4
        return [center + k * (i*a*p + j*b*q - d) for i, j, d in zip(sx, sy, gaps)], q
    N, roll = project()
    if fault != "missing" and min(N) >= 0:
        yield N, roll
        return
    # Several different tripods can satisfy complementarity under the same deformation.
    for free in range(4):
        if (fault == "missing" and free != wheel) or (fault != "missing" and N[free] >= 0):
            continue
        initial = gaps[free]
        gaps[free] += 1
        gradient = project()[0][free] - N[free]
        gaps[free] = initial - N[free] / gradient
        reacted, q = project()
        gaps[free] = initial
        check(reacted[free], 0)
        if min(reacted) >= -1e-6:
            yield reacted, q


def torque(N, y, force, wheel, jam, split):
    # At zero yaw each side has fixed demand. Bound peak wheel load by bisection.
    peak = 0.
    for side in (1, -1):
        mu = .2 if split and side < 0 else .6
        target = force * (b + side * y) / (2*b)
        if jam and sy[wheel] == side:
            target -= mu * N[wheel]
        cap = [mu * N[i] / 1.5 for i in range(4) if i != wheel and sy[i] == side]
        if target < -1e-6 or sum(cap) < target - 1e-6:
            return None
        lo, hi = 0., target
        for _ in range(35):
            mid = .5 * (lo + hi)
            if sum(min(v, mid) for v in cap) >= target:
                hi = mid
            else:
                lo = mid
        peak = max(peak, hi)
    return .075 * 1.5 * peak


hits, rolled, total = Counter(), Counter(), Counter()
peak = 0.
multiple = flips = spread = 0
missing_rf = checks = 0
records = read("each_corner")
check(len(records), 1440)
for r in records:
    m, x, y, z = body[r["mass_case"]]
    bias, d, decel = (float(r[i]) for i in ("bias", "d", "g"))
    wheel, fault = positions.index(r["corner"]), r["fault"]
    W = m*g/scale
    demand = .02*W + m*g*decel
    branches = list(reactions(W, x+bias+d*z*demand/W, y-bias, z, wheel, fault))
    check(int(bool(branches)), r["stable"])
    group = (fault, r["surface"], decel)
    total[group] += 1
    def solve(N, offset):
        return torque(N, y-bias+offset, demand, wheel, fault == "jam" and decel > 0,
                      r["surface"] == "split")
    t = None
    if branches:
        N, roll = branches[0]
        check(N[wheel], r["gapN"])
        t = solve(N, 0)
        rolled[group] += int(solve(N, z*roll) is not None)
        if len(branches) > 1:
            multiple += 1
            spread = max(spread, abs(branches[0][0][wheel] - branches[1][0][wheel]))
            flips += int(any((solve(n, 0) is None) != (t is None) for n, _ in branches[1:]))
        if t is not None:
            check(t, r["torque"])
            hits[group] += 1
            if fault == "open" and decel == .02:
                peak = max(peak, t)
    if fault == "missing" and wheel == 1 and decel == .02 and r["surface"] == "even":
        checks += 1
        missing_rf += int(t is not None)
    check(int(t is not None), r["balance"])
print("multiple equilibrium rows, balance changes, peak ambiguity N", multiple, flips, round(spread, 3))
print("RF missing 0.02 g dry", missing_rf, "of", checks)
for group in sorted(total):
    check(total[group], 48)
    print(*group, hits[group], "of 48, with roll", rolled[group])
print("Open wheel 0.02 g peak factored Nm", round(peak, 3))

for r in read("roof"):
    if r["layout"] != "B":
        continue
    ties = int(r["ties"])
    stroke = float(r["stroke"])
    force = 2 * float(r["rest"]) * (float(r["fall"]) + stroke) / stroke
    axial = force * 43.7 / (7.9375 * ties)
    shear = force if ties == 1 else force * (15+32)/30
    vm = math.sqrt((8000 + axial)**2 + 3*shear**2) / 20.1
    check(axial, r["peak_tension"])
    check(vm, r["VM_MPa"])
    if force == 4050:
        print("ties", ties, "extra N, combined MPa", round(axial, 2), round(vm, 2))

for r in read("travel_stop"):
    v, latency, a = (float(r[i]) for i in ("velocity", "dead_time", "g"))
    check(1000*(v*latency + v*v/(2*a*g)), r["stopped_mm"])
    if (v, latency, a) == (.06, .25, .02):
        dv = .02*g*latency/scale
        print("unopposed grade during delay mm",
              round(1000*((v+dv/2)*latency + (v+dv)**2/(2*a*g)), 3))
