# SPDX-License-Identifier: MIT
"""R63 independent G60 load screens. python3 -B frame63.py <G60 results directory>"""
from pathlib import Path
from csv import DictReader
from math import hypot, asin, degrees
from sys import argv

def rows(name):
    with (Path(argv[1]) / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(DictReader(stream))

bounds = {a["id"]: tuple(map(float, a["bounds"].split())) for a in rows("armhost")}
def group(prefix):
    return [tuple((b[i] + b[i+3]) / 2 for i in range(3))
            for name, b in bounds.items() if name.startswith(prefix)]
def coords(prefix, i):
    return sorted(set(round(p[i], 5) for p in group(prefix)))

# T26. Treat the tray and each stringer as supported at two discrete stations.
# A negative reaction requires a positive tie or an alternate moment path.
outer, inner = coords("T26_root_M5x20_", 1)
lo, hi = coords("T26_root_M5x20_", 2)
rear, front = coords("T26_tie_M5x30_", 0)
root = bounds["T26_beam0"][0]
assert coords("T26_tie_M5x30_", 1) == [outer, inner]
assert rear == coords("T26_flush_M4x10_", 0)[0] and root == bounds["T29_yoke"][3]
print("G60. Conditional equilibrium screens only. Lengths mm, forces N.")
print(f"T26 M4 pan {len(group('T26_flush_M4x10_'))}, M5 ties {len(group('T26_tie_M5x30_'))}, M5 roots {len(group('T26_root_M5x20_'))}")
print(f"Tie x {rear:g}/{front:g}, beam y {outer:g}/{inner:g}, root plane x {root:g}, root pitch {hi-lo:g}")
print("kg x y | outer/inner reactions | inner front tie | outer/inner signed couples / pitch | original axial")
for row in rows("tray_tie"):
    if row["active_row"] != "2" or float(row["M6_edge"]) != 0:
        continue
    m, x, y = [float(row[k]) for k in ("load", "x", "y")]
    # Same 130.2 g pan and 1.5 factor as G60 joints.py. Excludes structural mass.
    p = [(mass * 1.5 * 9.80665, X, Y) for mass, X, Y in
         ((m, x, y), (.1302, 267, -219.1))]
    ties = {(a,b): sum(f * (X - u)/(a - u) * (Y - v)/(b - v) for f,X,Y in p)
            for a,u in [(rear, front),(front, rear)] for b,v in [(outer,inner),(inner,outer)]}
    support = [sum(f for (a,b),f in ties.items() if b == station) for station in (outer,inner)]
    axial = [sum(f * (a-root) for (a,b),f in ties.items() if b == station)/(hi-lo)
             for station in (outer,inner)]
    for i in range(3):
        assert abs(sum(f*(1,a,b)[i] for (a,b),f in ties.items()) -
                   sum(f*(1,X,Y)[i] for f,X,Y in p)) < 1e-6
    assert abs(sum(support) - float(row["vertical"])) < 1e-6
    print(f"{m:g} {x:g} {y:g} | {support[0]:.2f}/{support[1]:.2f} | {ties[front,inner]:.2f} | "
          f"{axial[0]:.2f}/{axial[1]:.2f} | {float(row['M4_axial']):.2f}")

# G46 output. Torque equilibrium about the centroid of three adjacent bearing sites.
holes = [(p[0],p[2]) for p in group("G46_output")]
def mean_xy(points):
    return tuple(sum(q)/len(points) for q in zip(*points))
def dist(a,b):
    return hypot(a[0]-b[0], a[1]-b[1])
center = mean_xy(holes)
r = sum(dist(h, center) for h in holes) / len(holes)
assert len(holes) == 16 and abs(r-31) < .001
screws = rows("output_group")
shoulder = [u for u in rows("joint_task") if u["joint"] == "S"]
torque = max(float(u["req"]) for u in shoulder)
screen = max(float(u["arrest_screen"]) for u in shoulder)
three = next(u for u in screws if int(u["active"]) == 3 and abs(float(u["torque"])-torque)<1e-5)
cluster = sorted(holes,key=lambda h: dist(h,holes[0]))[:3]
cc = mean_xy(cluster)
# Even the most favorable 150 N transverse load can offset at most 150 times eccentricity.
bound = (torque*1000 - 150*dist(cc,center)) / sum(dist(h,cc) for h in cluster)
print(f"Shoulder {torque:.3f} Nm. Three adjacent shanks only, max shear >= {bound:.1f} N vs group proxy {float(three['shear']):.1f} N.")
friction = .2*.5*float(three["proof_proxy"]) * len(holes) * r / 1000
print(f"Full group, clamp concentrated at bolt circle, mu 0.20 and half proof: {friction:.2f} Nm vs 9x gravity screen {screen:.2f} Nm.")

# Sleeve alignment. G60 joints.py uses radius 4.075 mm at the ring test.
d = bounds["G60_pin_L0_264"]
gap = 4.075 - (d[3]-d[0])/2
z0,z1 = coords("G60_pin_",2)
print(f"Sleeve radial screen {gap:.3f}. First end centered, second reaches bore at {degrees(asin(gap/(z1-z0))):.3f} deg in-plane skew.")
fit = rows("pin_fit")
for a in (0.12,0.15):
    cases = [u for u in fit if float(u["dx"]) == float(u["dz"]) == a]
    pins = set(u["pin"] for u in cases)
    assert len(pins) == 8
    print(f"dx=dz={a:.2f} radial remaining {gap-hypot(a,a):+.4f}. Interfering pins {len(set(u['pin'] for u in cases if int(u['hit'])))}/8.")
