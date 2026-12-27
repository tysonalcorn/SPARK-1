# SPDX-License-Identifier: MIT
"""Read only the L45 CSV directory. Research arithmetic, no hardware control."""
import csv
import math
import sys
from pathlib import Path


def read(name):
    with (Path(sys.argv[1]) / (name + "45.csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or any(r["release"] != "0" for r in rows):
        raise ValueError(name)
    return rows


def check(x, ref):
    if not math.isclose(x, float(ref), rel_tol=0, abs_tol=1e-6):
        raise ValueError((x, ref))


# G66 already includes one L44 at its corresponding allowance level. S63 starts from L42.
delta = math.fsum(float(r["kg"]) for r in read("delta"))
heads = {r["mode"]: r for r in read("heads")}
for mode, h in heads.items():
    check(float(h["L44"]) + delta, h["L45"])
    check(float(h["L45"]) - float(h["L42"]), h["L42_delta"])
for r in read("platform"):
    addition = delta if r["source"] == "G66" else float(heads[r["mode"]]["L42_delta"])
    check(float(r["ref"]) + addition, r["kg"])
    if (r["variant"], r["mode"], r["pose"], r["basis"]) == ("B", "high", "park", "trial"):
        print("B trial kg, L45 delta", round(float(r["kg"]), 6), round(delta, 6))

# Recover spring forces directly from the eight tabulated skewed displacements.
load = {r["event"]: r for r in read("load")}
seats, offsets, contacts = map(read, ("stations", "offset", "contact"))
check(len(offsets), 8)
for r in offsets:
    w = load[r["event"]]
    dx, dy, dz, u, v = (float(r[i]) for i in ("dx", "dy", "dz", "ux", "uy"))
    F, X, Y, Fx, Fy = [0.] * 5
    for seat in seats:
        if seat["i"] in r["removed"]:
            continue
        x, y = float(seat["rx"])/90, float(seat["ry"])/90
        skew = (.2, -.2, .05, -.1, .2, -.15)[int(seat["i"])]
        def force(move, gap):
            return math.copysign(800 * max(abs(move)-gap-skew, 0), move)
        p = force(dz + u*x + v*y, 1.4)
        q = force(dx*x + dy*y, 1.5)
        F += p
        X += p*x*.09
        Y += p*y*.09
        Fx += q*x
        Fy += q*y
    angle = math.radians(float(r["angle"]))
    check(F, float(r["sign_f"])*float(w["Fa"]))
    for moment, radial, direction in ((X, Fx, math.cos(angle)), (Y, Fy, math.sin(angle))):
        check(moment, direction * float(w["M"]) * float(r["sign_m"]))
        check(radial, direction * float(w["Fr"]))
    hits = [a for a in contacts if (a["rail"], a["event"]) == (r["rail"], r["event"])
            and a["part"] == "roof" and int(a["hits"])]
    if hits:
        print("roof interference", r["event"], r["rail"], "first sampled fraction",
              min(float(a["fraction"]) for a in hits), "edge mm", round(abs(dz)+98.5*math.hypot(u,v)/90, 3))

# Impulses end before the rectangular brake onset in the selected pulse cases.
# Compute drift to onset and dissipate kinetic energy with net opposing torque.
cuts = []
for r in read("edge"):
    if (r["event"], r["path"], r["lag_ms"], r["cut_ms"]) != ("pulse", "jam", "37", "20"):
        continue
    J, br, bias, rpm, motor, pulse = (float(r[i]) for i in ("J","brake_Nm","bias","rpm","motor","pulse"))
    lag, p = .037, float(r["pulse_ms"])/1000
    def travel(cut):
        w = rpm*math.pi/30
        v = w + (pulse*p + motor*cut + bias*lag)/J
        drift = (w+v)*lag/2 + (pulse*p*(lag-p) + motor*cut*(lag-cut))/(2*J)
        return 1 + math.degrees(drift + J*v*v/(2*(br-bias)))
    lo, hi = 0, lag
    for _ in range(45):
        mid = (hi + lo)/2
        if travel(mid) > 10:
            hi = mid
        else:
            lo = mid
    check(1000*lo, r["max_cut_ms"])
    cuts.append(J)
    print("J, deg at 20 ms, max cut ms, sustained reserve Nm",
          J, round(travel(.020), 5), round(1000*lo, 5), round(br-bias-motor, 5))

if sorted(cuts) != [.028, .03749725, .052]:
    raise ValueError("Missing inertia case")

# Remove the unknown initial stored energy by differencing the 70 and 140 ms margins.
power = read("power")
for state in ("corner", "winter"):
    q = {(round(float(r["ms"])), int(r["charger"])): r for r in power
         if r["state"] == state and r["option"] == "dual_sensor" and r["R_bleed"] == "2200"}
    draw = (float(q[70,11]["margin_J"]) - float(q[140,11]["margin_J"]))/.070
    net = float(q[70,11]["net_W"])
    slope = float(q[70,12]["net_W"]) - net
    max_charge = 11 + 25 - float(q[70,11]["peak_W"])
    for ms in (70, 105, 140):
        seconds = ms/1000
        minimum = 11 + (draw*seconds/(10-seconds) - net)/slope
        period = seconds*(1+draw/net)
        if float(q[ms,11]["margin_J"]) > 0:
            check(period, q[ms,11]["period_floor_s"])
        print(state, ms, "ms, charge timing only at 11 W, ten-second min/max charger W, storage margin J",
              *(round(x, 4) for x in (period, minimum, max_charge, float(q[ms,11]["margin_J"]))))
