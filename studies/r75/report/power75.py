# SPDX-License-Identifier: MIT
"""EE75 table audit. Run python3 -B power75.py PATH_TO_ee75/tables"""
import csv
from itertools import product
from math import sqrt
from pathlib import Path
import sys


def read(name):
    with (Path(sys.argv[1]) / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert all(r["release"] == "0" for r in rows)
    return rows


def check(row, **values):
    for key, expected in values.items():
        assert abs(float(row[key]) - expected) < 2e-8, (key, expected, row[key])


# Each rail has its own allowance. Totals cannot authorize sharing power.
duties = read("duties")
by_case = {}
for r in duties:
    cap, drive, upper = map(float, (r["each"], r["DWh"], r["UWh"]))
    d, u = cap - 1.05*drive, cap - 1.05*upper
    check(r, Dmargin=d, Umargin=u)
    by_case[r["route"], r["env"]] = (d, u)
assert len(duties) == 12 and set(by_case) == set(product(
    ("mixed3", "mixed4", "survey"), ("warm", "mild", "cold", "oldCold")))
assert [k for k, v in by_case.items() if min(v) >= 0] == [("mixed3", "warm")]
print("12 route cases with 1.05 demand factor. Only warm mixed3 has two positive margins.")
for r in duties:
    if r["env"] == "mild":
        d, u = by_case[r["route"], r["env"]]
        print(f"{r['route']} mild D/U {d:+.2f}/{u:+.2f} Wh, net {d+u:+.2f} Wh. Inherited first reserve {r['bound']} at {float(r['min_to_reserve']):.2f} min.")
print("Demand, export overhead and first-reserve timing inherited. No phase trajectory replay.")

# Low-current solution to I(Vsend - I R) = device/efficiency. The 20 C
# conductor loop is inferred from the table, with 0.00393/K copper slope.
bench = read("bench")
loads = {"logic": 18.78, "motion": 48.39}
currents = {}
for r in bench:
    v, temp, eff, contact = map(float, (r["send"], r["conductor_C"], r["efficiency"], r["contact"]))
    cu = .06662 * (1 + .00393*(temp-20))
    resistance = cu + 2*contact
    p = loads[r["pair"]]
    i = 2*p/eff / (v + sqrt(v*v - 4*resistance*p/eff))
    check(r, device_W=p, R_loop=resistance, current=i, head_V=v-i*resistance,
          converter_W=p/eff-p, Cu_W=i*i*cu, plug_W=i*i*2*contact)
    currents[r["pair"], v, temp, eff, contact] = i
assert len(bench) == 32 and set(currents) == set(product(
    loads, (21.6, 24), (20, 85), (.75, .88), (.01, .04)))
worst = max(currents, key = currents.get)
assert worst == ("motion", 21.6, 85, .75, .04)
total = sum(currents[(rail,) + worst[1:]] for rail in loads)
print(f"32 steady bench cases. 21.6 V, 85 C, 75%, 40 mOhm/contact. Motion {currents[worst]:.4f} A vs {currents['motion',21.6,20,.75,.04]:.4f} A at 20 C.")
print(f"Coincident logic and motion would draw {total:.4f} A, {21.6*total:.2f} W. No startup or thermal rating.")

panel = read("control_power")
assert sorted(int(r["count"]) for r in panel) == list(range(7))
for r in panel:
    i = .015*int(r["count"])
    check(r, I_A=i, panel_W=5*i)
    assert r["monitor_current"] == "TBD" and "TBD" in r["normal_supply"]
print("Six indicators alone 90 mA, 0.45 W at 5 V. Proof supply and monitor draw unknown. No privacy or isolation credit.")
