# SPDX-License-Identifier: MIT
"""Run with one EE67 tables directory. Offline accounting only."""
import csv
import math
import sys
from pathlib import Path

def read(name):
    with (Path(sys.argv[1]) / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or any(r["release"] != "0" for r in rows):
        raise ValueError("Missing records or unexpected release state")
    return rows

def check(actual, reference):
    if not math.isclose(actual, float(reference), rel_tol=0, abs_tol=2e-5):
        raise ValueError((actual, reference))

def one(data, **criteria):
    row, = (r for r in data if all(r[k] == str(v) for k, v in criteria.items()))
    return row

loads, summary, impedance, wheels = map(read, ("loads", "energy", "impedance", "kinco"))
# Cutoff sensitivity from EE67, with 80% health and 80% dispatch.
room = (1355.4 - (29.281 - 26) * 39.5) * .8 * .8
mild = room * .85

def stages(key, route):
    series = [r for r in loads if r["key"] == key and r["route"] == route]
    if [int(r["idx"]) for r in series] != list(range(30 if route == "survey" else 18)):
        raise ValueError("Missing or reordered phases")
    return series

def integral(rows, rail, cap=math.inf):
    used = minutes = 0
    for r in rows:
        w, dt = float(r[rail]), float(r["s"]) / 3600
        minutes += 60 * max(0, min(dt, (cap - used) / w))
        used += w * dt
    return used, minutes

for route in ("mixed3", "mixed4", "survey"):
    rows = stages("reassign", route)
    for state, capacity in (("mild", mild), ("cold", room * .65)):
        for growth in (1, 1.05):
            ref = one(summary, key="reassign", route=route, state=state, growth=growth)
            check(capacity, ref["cap"])
            limits = []
            for rail in "UD":
                demand, minutes = integral(rows, rail, capacity / growth)
                check(demand, ref[rail])
                check(capacity - growth * demand, ref[rail + "left"])
                limits.append(minutes)
            check(min(limits), ref["to_reserve"])
            print(route, state, growth, "reserve or end (min)", round(min(limits), 3))

# Vary the fixed load transferred to U. Solve both energy inequalities separately.
for key, shift in (("reassign", 21), ("G9EA", 18)):
    mixed = stages(key, "mixed3")
    u, d = (integral(mixed, rail)[0] for rail in "UD")
    for scale in (1, 1.05):
        lower = shift + .89 * (d - mild / scale) / 3
        upper = shift + .84 * (mild / scale - u) / 3
        print(key, scale, "D needs >=, U allows <= (W)", round(lower, 3), round(upper, 3))
    equal = (d - u) / (3 / .84 + 3 / .89)
    print("ideal balanced shift W, max growth %", round(shift + equal, 3),
          round(100 * (mild / (u + 3 * equal / .84) - 1), 3))

# Cold source at 20% charge. Check limits against stage demand and total resistance.
survey = stages("reassign", "survey")
for r in impedance:
    if r["T"] != "0":
        continue
    stage = survey[int(r["idx"])]
    watts = float(stage["D"]) * float(r["load"])
    check(watts, r["watts"])
    loom = float(r["downstream_mOhm"])
    ohms = (float(r["pack_estimate"]) + loom) / 1000
    amps = min(19, (44.759 - 41.5) / ohms)
    available = amps * (44.759 - amps * ohms)
    check(available - watts, r["margin"])
    vmin = max(41.5, watts / 19)
    pack_limit = 1000 * vmin * (44.759 - vmin) / watts - loom
    check(pack_limit, r["pack_mOhm"])
    if r["span"] == "30" and r["stage"] in ("door sill", "restart"):
        print(r["stage"], r["load"], "available, required W, max pack mOhm",
              round(available, 3), round(watts, 3), round(pack_limit, 3))
    if r["stage"] == "interroom" and r["span"] == "180" and r["load"] == "1.0":
        mean_wake = 120 * 6 * float(stage["wake"]) / float(stage["s"])
        gap = available - float(stage["U"]) - 120
        print("wake margin W, with mean removed", round(gap, 3), round(gap + mean_wake, 3))

low, high = (one(wheels, route="mixed3", contact="trial", logic=x) for x in (24, 96))
check(float(high["D"]) - float(low["D"]), 72 * 3 / .89)
print("UK logic W affordable at 3 h", round(24 + (mild - float(low["D"])) * .89 / 3, 3))
