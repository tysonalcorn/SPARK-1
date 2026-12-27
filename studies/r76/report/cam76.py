# SPDX-License-Identifier: MIT
"""P05 static comparison. Arguments: L53 study root and EE76 tables directory."""
import csv
import sys
from itertools import product
from pathlib import Path

head, ee = map(Path, sys.argv[1:])
floor = 4.75  # comparison threshold only

def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    assert data and all(r["release"] == "0" for r in data)
    return data

def close(a, b):
    assert abs(float(a) - float(b)) < 1e-8, (a, b)

def slope(c):
    return 2 * .239 * (1 + .00393 * (c-20))

legs = [r for r in rows(ee/"lengths.csv") if r["id"] == "P05"]
assert sorted(r["side"] for r in legs) == ["body", "head"]
minimum = sum(float(r[k]) for r in legs for k in ("model_mm","tail_allowance","terminal_allowance"))
proposed = sum(float(r["proposed_mm"]) for r in legs)
close(proposed, 1200)
baseline = {}
for r in rows(ee/"voltage.csv"):
    if r["link"] == "P05" and float(r["m"])*1000 == proposed:
        k = tuple(float(r[j]) for j in ("V","C","A","extra_ohm"))
        assert k not in baseline
        close(r["limit"], floor)
        baseline[k] = float(r["at_load"])

axes = [(4.75,5,5.1),(20,60,80),(.2,.3,.5),(0,.1),(1.8,2.4),(0,1,3),(990,1010)]
remaining = set(product(*axes))
matched, triple, limits = set(), {}, {}
for r in rows(head/"lamp53.csv"):
    key = tuple(float(r[j]) for j in ("port","C","camera","extra","assumed_Vf","branches","R"))
    remaining.remove(key)
    v,c,i,x,vf,n,res = key
    z = .270 + .165 + x + slope(c)*proposed/1000
    # Verify Kirchhoff's current balance at each reported output voltage.
    out = float(r["load_V"])
    branch = max(0., (out-vf)/res) if n else 0.
    close(z, r["loop"])
    close((v-out)/z, i+n*branch)
    close(branch*1000, r["each_mA"])
    close(branch**2*res*1000, r["each_resistor_mW"])
    close(out-floor, r["to_screen"])
    at_floor = i + n*(floor-vf)/res
    required = floor + z*at_floor
    close(required, r["minimum_port"])
    assert int(r["all_three"]) == (n == 3)
    if n == 0 and key[:4] in baseline:
        close(out, baseline[key[:4]])
        matched.add(key[:4])
    if n == 3:
        triple[key] = out
        if (v,i,x) == (5,.2,.1):
            limits[c,vf,res] = 1000*((v-floor)/at_floor - .435 - x)/slope(c)
assert not remaining and len(matched) == len(baseline) == 24
assert len(triple) == 216 and sum(out >= floor for out in triple.values()) == 54
print("648 DC cases. EE76 1.2 m baseline matched 24/24. Three branches present 216, voltage screen met 54.")
for c in (20,60,80):
    vals = [triple[5,c,.2,.1,vf,3,res] for vf,res in product(axes[4],axes[6])]
    base = 5-.2*(.535+1.2*slope(c))
    print(f"5 V, +100 mOhm, {c} C: 200 mA total {base:.6f} V, camera 200 mA plus lamps {min(vals):.6f} to {max(vals):.6f} V, {sum(v>=floor for v in vals)}/4 meet 4.75 V.")
best = max(m for (c,_,_),m in limits.items() if c==80)
assert best < minimum < limits[60,1.8,990] < proposed
print(f"Same 80 C case: best three-lamp length ceiling {best:.2f} mm vs EE76 modeled minimum with allowances {minimum:.2f} mm, short {minimum-best:.2f} mm.")
print("Count indicators once. No startup, optical, isolation or permission proof. Keep disconnected.")
