# SPDX-License-Identifier: MIT
"""EE73 offline constant-power replay. Run python3 -B pulse73.py path/to/tables.

Path impedances, source voltages and stage choices are the study's assumptions.
Current and voltage screen delivery, not state of charge or measured performance.
"""
import csv
import hashlib
import math
from pathlib import Path
import sys


def require(ok, field):
    if not ok:
        raise ValueError(field)


def audit_rows(path, digest):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, path.name)
    with path.open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["id"] == "audit"]


def main(folder):
    volts = audit_rows(folder/"voltage.csv",
                       "149df54aaee0a5a62a01abaec00ebd04d280a336c0e0396ad83dea8482f54f78")
    loads = audit_rows(folder/"load.csv",
                       "30a597f14d74f658ebcfdb82e4e1240bfd37cb88eeb289ef4b8a166fc735c2f8")
    vmin, imax, factor = 41.5, 19, 1.05
    d_terms = "Dlogic Dmonitor Dfan Dswitch D24loss Dmotor Drelease Dprotect DparkControl".split()
    for row in loads:
        require(abs(sum(float(row[k]) for k in d_terms)-float(row["D"])) < 1e-5, "drive terms")
    cases = {}
    for r in volts:
        route, rail, phase = r["route"], r["rail"], r["stage"]
        duration = int(r["s"])
        matching = [q for q in loads if q["route"] == route and q["stage"] == phase]
        require(r["release"] == "0" and matching, "stage")
        raw = max(float(q[rail]) for q in matching)
        watts = factor*raw
        oc, ohms = float(r["Vin"]), float(r["R"])
        # Higher terminal voltage root of V^2 - Voc V + P R = 0.
        v = (oc + math.sqrt(oc*oc-4*ohms*watts))/2
        amps = watts/v
        # Both conditions must hold simultaneously for the same rail.
        cap_a = min(imax, (oc-vmin)/ohms)
        cap = cap_a*(oc-ohms*cap_a)
        necessary_v = max(vmin, watts/imax)
        rmax = (oc-necessary_v)*necessary_v/watts
        for field, value in (("W", watts), ("V", v), ("A", amps), ("max_R", rmax),
                             ("top_W", cap), ("margin", cap-watts)):
            require(abs(float(r[field])-value) < 0.0001, field)
        require((cap >= watts) == (v >= vmin and amps <= imax), "binding constraint")
        key = (route, rail, duration, int(r["T"]), r["path"])
        cases[key] = (watts, cap, v, amps, rmax)
    require(len(volts) == len(cases) == 72, "pulse count")
    print("72 model rows matched. Survey drive, 41.5 V minimum, 19 A maximum, 5% demand allowance.")
    for sec, name in ((2, "sill"), (30, "restart")):
        for temp in (20, 0):
            for path in ("paired", "retained"):
                w, cap, v, amps, limit = cases["survey", "D", sec, temp, path]
                print(f"{name} {sec}s {temp}C {path}: need {w:.2f} W, cap {cap:.2f} W, "
                      f"margin {cap-w:+.2f} W, request {v:.3f} V {amps:.3f} A, max {limit:.5f} ohm")
    sill, car = [next(q for q in loads if q["route"] == "survey" and q["stage"] == k)
                 for k in ("door sill", "car sill")]
    require(sill["D"] == car["D"], "unequal sill loads")
    motor = float(sill["Dmotor"])
    other = float(sill["D"]) - motor
    cold = cases["survey", "D", 2, 0, "paired"][1]
    allowed_motor = cold/factor-other
    require(motor > cold and allowed_motor > 0, "cold motor bound")
    print(f"Both sill rows request {motor:.2f} W in motors alone before the 5% allowance, "
          f"already {motor-cold:.2f} W above the entire cold paired limit.")
    print(f"Keeping {other:.2f} W other loads leaves {allowed_motor:.2f} W for motors before allowance, "
          f"{100*(1-allowed_motor/motor):.1f}% below modeled demand.")
    print("Aggregated stage times do not establish pulse duration. Failed requests are not delivered power.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
