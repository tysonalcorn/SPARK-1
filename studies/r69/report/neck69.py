# SPDX-License-Identifier: MIT
"""R69. Independent L46 numerical screens only. Pass the L46 table directory."""
from pathlib import Path
from math import degrees, expm1, isclose, pi
import csv
import sys


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(stem, n):
    with (Path(sys.argv[1]) / (stem + "46.csv")).open(encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    check(len(data) == n and all(r["release"] == "0" for r in data), stem)
    return data


def match(value, field):
    check(isclose(value, float(field), abs_tol=1e-9), (value, field))


# Advance to engagement by impulse centroid, then dissipate kinetic energy.
# Both finite drive pulses expire before the shortest engagement delay.
def grid(torque, cut, late):
    opposition = .882 - .21 - (torque if cut < 0 else 0)
    if opposition <= 0:
        return []
    shock = .06 * 4.085235735 * .012504
    points = []
    for i in range(1, 601):
        rpm = i / 100
        speed = rpm * pi / 30
        t = .064 + late / 1000 + 60 / (16384 * rpm)
        u = t if cut < 0 else cut / 1000
        impulse = .21 * t + torque * u + shock
        moment = .105 * t**2 + torque * u * (t - u / 2) + shock * (t - .0015)
        travel = max(speed * t + moment / J + (J * speed + impulse)**2 / (2 * J * opposition)
                     for J in (.028, .037506465, .052))
        points.append((1 + degrees(travel), rpm))
    return points


for r in rows("band", 96):
    a = grid(float(r["Nm"]), int(r["cut_ms"]), float(r["late"]))
    good = [rpm for deg, rpm in a if deg <= 10]
    check(len(good) == int(r["points"]), r)
    if good:
        match(good[0], r["min_rpm"])
        match(good[-1], r["max_rpm"])
    if a:
        angle, rpm = min(a)
        match(angle, r["minimax_deg"])
        match(rpm, r["best_rpm"])
    else:
        check(r["minimax_deg"] == r["best_rpm"] == "", r)

for torque, cut in ((.24, -1), (.26, -1), (2.68, 10)):
    low, high = 0., 20.
    for _ in range(22):
        mid = (low + high) / 2
        if min(grid(torque, cut, mid))[0] <= 10:
            low = mid
        else:
            high = mid
    print(f"{torque:g} Nm cut {cut} ms, grid extra delay boundary {low:.3f} ms")

# Forward solve the stopped winding step at the tabulated time.
for r in rows("short", 36):
    current = -float(r["V"]) * expm1(-.418 * float(r["reach_us"]) * 1e-6 / .0006227) / .418
    match(current, r["A"])
    match(current * .13, r["T"])
    match((current * .13 / .2011)**2, r["copper"])
    if float(r["V"]) == 24 and float(r["T"]) in (.24, .26):
        print(r["T"], "Nm reached at", round(float(r["reach_us"]), 3), "us")

for r in rows("budget", 135):
    torque = float(r["T"])
    load = {"integrated": 0, "separate": 6.16, "extra": 8.16}[r["label"]]
    base = 10.1 + (.72 + load) / .85
    brake = {"idle": 0, "recharge": 11, "pickup_direct": 42.6 / .85,
             "yaw": 6.637 / (.85 * .88), "yaw_charge": 11}[r["mode"]]
    motor = torque**2 * (.2011**-2 + .075 / .13**2) + torque * pi / 30
    total = base + brake + (motor / .82 if r["mode"].startswith("yaw") else 0)
    match(total, r["total"])
    match(25 - total, r["margin"])
    if torque == .24 and r["label"] == "separate" and r["mode"] == "yaw":
        print(f"Separate electronics before motor {base + brake:.3f} W")
    if torque == .24 and r["label"] == "integrated" and r["mode"] == "yaw_charge":
        print(f"Buffered margin {25-total:.3f} W, extra loss at motor {(25-total)*.82:.3f} W")

# For each fixed direction, support and screw, gap is affine in load.
# Taking the minimum gives a concave curve, even if the active screw changes.
d = [r for r in rows("flex", 168) if r["step_deg"] == "2.5" and
     r["event"] == "combined" and r["lost"] in {"X1", "Y1", "X-1", "Y-1"}]
g = []
for scale in (1., 4.8, 11.1):
    group = [r for r in d if float(r["mult"]) == scale]
    check(len(group) == 8, scale)
    g.append(min(float(r["screw_gap_mm"]) for r in group))
a, b, c = g
check(a > 0 > b > c, g)
lower = 1 + 3.8 * a / (a - b)
upper = 4.8 + 6.3 * b / (b - c)
check(1 < lower <= upper < 4.8, g)
print(f"Combined single rail loss gaps {g}, model first contact {lower:.5f} to {upper:.5f} times load")

lo,hi=0.,20.
for _ in range(30):
    mid=(lo+hi)/2
    if min(grid(2.68,mid,0))[0] <= 10:lo=mid
    else:hi=mid
print('2.68 Nm longest ideal fault duration across the sampled speed grid, no added delay',round(lo,4),'ms')

lo,hi=0.,20.
for _ in range(30):
    mid=(lo+hi)/2
    if grid(2.68,mid,0)[99][0]<=10:lo=mid
    else:hi=mid
print('2.68 Nm ideal fault duration limit at 1 rpm',round(lo,4),'ms')
assert 10.55<lo<10.57
