# SPDX-License-Identifier: MIT
"""S69 planar pose and time review. Run python3 -B reach74.py studies/s69"""
from csv import DictReader
from hashlib import sha256
from math import cos, sin, radians, dist
from pathlib import Path
import sys


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, digest):
    check(sha256(path.read_bytes()).hexdigest() == digest, path.name)
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f))
    check(all(r["release"] == "0" for r in rows), "research only")
    return rows


def main(root):
    rows = read(root/"out/poses.csv", "8c99c3311e237ad3a86690471779744e587655bc74d7d8a2b43b20cb1107ada7")
    peaks = read(root/"out/peaks.csv", "2e4c8b87e02628a63a0b1d5e33bd4b0980f166e466e02a8b6e748f247d758708")
    check(len(rows) == 565 and len(peaks) == 20, "counts")
    for task, count in zip(("tray", "cable", "button_865", "button_1016", "button_1219.2"),
                           (143, 107, 105, 105, 105)):
        sample = [r for r in rows if r["task"] == task]
        check(len(sample) == count, task)
        intervals = []
        elapsed = 0
        button = task.startswith("button")
        for i, r in enumerate(sample):
            def vals(keys):
                return tuple(float(r[k]) for k in keys.split())
            joint = vals("S elbow wrist")
            a, b, c = map(radians, vals("S F W"))
            dx, dz = (198, 18.5) if button else (178, 0)
            x = -12.6+315*cos(a)+305*cos(b)+dx*cos(c)-dz*sin(c)
            z = 930+315*sin(a)+305*sin(b)+dx*sin(c)+dz*cos(c)
            p = complex(x, z)
            check(int(r["n"]) == i and float(r["gap"]) == 34 and
                  abs(p-complex(*vals("tool_x tool_z"))) < 1e-6, "forward reach")
            check(dist(tuple(map(radians, joint)), (a, b-a, c-b)) < 1e-7, "angles")
            dt = float(r["dt_s"])
            if i in (0, count-1):
                check(dist(joint, (-113, 125, -86)) < 1e-7, "park")
            if i:
                expected = max(abs(p-prev)/100, *(abs(u-v)/20 for u, v in zip(joint, last)))
                check(abs(dt-expected) < 1e-7, "chord or joint rate")
                if dt > 1e-8:
                    intervals.append(((p-prev)/dt, dt, r["stage"]))
            elapsed += dt
            check(abs(elapsed-float(r["t_s"])) < 1e-6, "clock")
            article = complex(*vals("artifact_x artifact_z"))
            if task == "cable":
                check(article == 137+525j, "cable moved")
            if task == "tray":
                target = 277+492j if i < 35 else p if i <= 87 else 425+512j
                check(abs(article-target) < 1e-6, "indexed transfer")
                if i in (35, 88):
                    check(dt == 0 and abs(article-p) < 1e-6, "pin time")
            prev, last = p, joint
        # Difference of interval-mean velocities cannot exceed a bounded
        # acceleration times the separation of the interval midpoints.
        lower, before, after = max((.002*abs(u-v)/(dt+ds), k, h)
                                  for (u, dt, k), (v, ds, h) in zip(intervals, intervals[1:]))
        print(f"{task} {count} samples, {elapsed:.4f} s, peak acceleration at least "
              f"{lower:.3f} m/s^2 ({before} to {after}) on the recorded clock")
        if task == "tray":
            check(any(u.imag < -99.999 and v.imag > 99.999
                      for (u, _, _), (v, _, _) in zip(intervals, intervals[1:])), "reversal")
            for case in ("0", "1"):
                tray = [q for q in peaks if q["task"] == task and q["assignment_retired"] == case]
                mass = sorted((float(q["cargo_kg"]), float(q["S"])) for q in tray)
                check(len(mass) == 3 and mass[-1][0] == .5 and mass[-2][0] == .25, "payload")
                slope = (mass[-1][1]-mass[-2][1])/.25
                check(abs(mass[0][1]+slope*(.5-mass[0][0])-mass[-1][1]) < 1e-6, "slope")
                print(f"Retired={case}, 500 g shoulder screen {mass[-1][1]:.3f} Nm, "
                      f"increment {slope:.3f} Nm/kg. No payload certification.")
        if button:
            h = float(task.split("_")[1])
            check(abs(max(float(r["tool_x"]) for r in sample)-604) < 1e-6, "stroke")
            check(all(abs(float(r["tool_z"])-h) < 1e-6 and
                      abs(float(r["tool_x"])-(602+.5*min(i-48, 56-i))) < 1e-6
                      for i, r in enumerate(sample) if 48 <= i <= 56), "target")
            for case in ("0", "1"):
                pair = [r for r in peaks if r["task"] == task and r["assignment_retired"] == case]
                low, high = sorted(pair, key=lambda q: float(q["button_N"]))
                for axis, lever in (("S", abs(h-930)), ("W", 18.5)):
                    delta = float(high[axis])-float(low[axis])
                    check(abs(delta-1.5*(10-5)*lever/1000) < 1e-6, "button moment")
    print("Fixed 34 mm opening. Tray pin changes take zero time between stages.")
    print("Opposite full-speed tray chords require retiming for smooth reversal. Cable remains fixed.")
    print("5 to 10 N button moment increments match. No measured pressure, payload or motion rating.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
