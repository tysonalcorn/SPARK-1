# SPDX-License-Identifier: MIT
"""R62. Run with the EE60 directory or its exact study ZIP. No hardware access."""
import csv
import hashlib
import io
import math
from pathlib import Path
import sys
import zipfile

root = Path(sys.argv[1])
digests = {
    "L37_energy": "757ae08223ab1b3542b19080e421431362c068501bce22bf3438992082e6971b",
    "L37_supply": "11fc5eb01e0f0f5bf3a3317382d25eacecd1a9927ab21278c2af9b1118055a9b",
    "M56_interval": "c202748ce69ced35a7892e2a1bdafe291650ccf71c45483b4794535237c4f0a7",
}


def read(name):
    path = f"tables/{name}.csv"
    if root.is_dir():
        data = (root / path).read_bytes()
    else:
        with zipfile.ZipFile(root) as archive:
            data = archive.read("hardware/electrical/ee60/" + path)
    if hashlib.sha256(data).hexdigest() != digests[name]:
        raise ValueError(f"unexpected input {path}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def same(a, b):
    if abs(float(a) - float(b)) > 1e-5:
        raise ValueError((a, b))


def bus(watts, voc, ohms):
    # Smaller positive current root of the constant-power load equation.
    i = 2 * watts / (voc + math.sqrt(voc**2 - 4 * ohms * watts))
    return voc - ohms * i, i


energy, supply, legs = map(read, digests)
frac = .8 * .85 * .8
v1 = 51.8 * 29 * frac
u30 = 48 * 30 * frac
print("R62 EE60 digital bounds only. Frozen load aggregates, no dispatch credit.")
print(f"Wh available  U30 {u30:.2f}  V1 {v1:.2f}  V2 at 55/45 {v1/.55:.2f}")
for control in ("8", "18"):
    print(f"\n{control} W controls. Upper-only U30/V1 and separate shared-bank V2.")
    e = {(r["pack"], r["route"]): r for r in energy
         if r["starts"] == "per_min_ceil" and r["host"] != "G58_120"
         and r["cl"] == "aged0" and r["controls"] == control}
    for route in ("mixed3", "mixed4", "survey"):
        a, b, c = (e[k, route] for k in ("B30", "V1", "V2"))
        h = float(a["minutes"]) / 60
        upper = float(a["U"])  # No custom traction charged to the OEM upper pack.
        wireless = upper + 2 * h
        total = wireless + float(c["D"])
        same(b["U"], wireless)
        same(c["U"], wireless)
        same(v1 - wireless, b["spare"])
        same(v1/.55 - total, c["spare"])
        # Illustrative OEM single battery only, 90% accessory conversion, 150 W base.
        nominal = (upper/.9 + 150*h) / frac
        print(f"{route:6} U30 demand {upper:.2f} Wh, margins U30 {u30-upper:+.2f}"
              f" V1 {v1-wireless:+.2f} V2 {v1/.55-total:+.2f} Wh,"
              f" OEM single {nominal:.1f} Wh nominal")
        if route == "mixed3":
            print(f"  U30 at 70% health {u30*.7/.8-upper:+.2f} Wh,"
                  f" minimum health {100*upper/(1440*.85*.8):.2f}%,"
                  f" V2 maximum sustained fraction {100*v1/total:.2f}%")
        if route == "survey":
            if control == "8":
                # Remove wireless receiver/frame and revert to one 6 kg pack.
                vkg = float(b["vehicle_sensitivity_kg"]) - 28
                for kind, kg in (("U30", vkg-2.229014-9.6+6), ("V1", vkg)):
                    print(f"  {kind} payload {kg:.3f} kg,"
                          f" unallocated after reversing 8.415 kg credit {100-kg-8.415:.3f} kg")

    # Compare two distinct rails. No credit for drawing power from OEM traction.
    tests = [r for r in supply if r["controls"] == control and r["pick"] == "overlap"
             and r["pack"] in ("V1", "V2")]
    for r in tests:
        u, d = float(r["U"]), float(r["D"])
        split = 1 if r["pack"] == "V1" else .55
        v, i = bus((u+d)*split, float(r["openV"]), float(r["R"]))
        same(v, r["bus"])
        same(i, r["element_A"])
        same(42 + float(r["voltage_margin"]), v)
        same(15.5 - i, r["source_margin"])
        if d:
            coils = 60.6 if r["brake"] == "simultaneous" else 6.7
            same((129.41537493 + 4*(48*4.5 + coils))/.94, d)
    one = next(r for r in tests if r["pack"] == "V1")
    u = float(one["U"])
    uv, ui = bus(u-2, 44, .2)
    vv, vi = bus(u, 44, .2)
    print(f"Overlap head {one['head']} W vs 25 W. OEM accessory {u-2:.2f} W."
          f" At 44 V, 200 mOhm U30 {uv:.3f} V {ui:.2f} A, V1 {vv:.3f} V {vi:.2f} A")
    print(f"  R ceiling at 44 V to hold 40.5 V U30 {40500*(44-40.5)/(u-2):.1f}"
          f" or 42 V V1 {42000*(44-42)/u:.1f} mOhm")
    d = max(float(r["D"]) for r in tests)
    print(f"  V2 simultaneous D needs {d/20:.2f} V at 20 A,"
          f" ideal equal at 58.1 V {(u+d)/116.2:.2f} A each,"
          f" one surviving at 58.1 V {(u+d)/58.1:.2f} A if unabated")

    # Recompute timetable, placing a single delay on each of four legs.
    rows = [r for r in legs if r["controls"] == control]
    rooms = [j for r in rows for j in range(int(r["first"]), int(r["last"])+1)]
    if rooms != list(range(1,25)):
        raise ValueError("room coverage")
    net = 42*10.3*.85 - 45
    times = []
    caps = []
    for late in range(len(rows)):
        parallel = sequential = 0
        for j, r in enumerate(rows):
            m = float(r["minutes"]) + 30*(late == j)
            use = float(r["upper_w_delay" if late == j else "upper"]) + 2
            same(v1 - float(r["upper_w_delay"]) - 2, r["margin"])
            base = m * 150/60
            caps.append(base/frac)
            parallel += m
            sequential += m
            if j+1 < len(rows):
                charge = (60*use/net, 60*base/500)
                parallel += 11 + max(charge)
                sequential += 11 + sum(charge)
        times.append((parallel, sequential))
    worst_margin = min(float(r["margin"]) for r in rows)
    print(f"V1 home 3 returns, 150 W base/500 W net, {max(caps):.1f} Wh OEM nominal,"
          f" simultaneous/sequential {max(t[0] for t in times):.1f}/{max(t[1] for t in times):.1f} min")
    print(f"  tightest upper leg {worst_margin:.2f} Wh,"
          f" minimum delivered mean {(v1-worst_margin)/(29*frac):.3f} V at assumed usable Ah")
