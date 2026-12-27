"""Independent G62 digital screen. Pass a G62 results directory or its review ZIP."""
import csv
import io
import math
import sys
from pathlib import Path
from zipfile import ZipFile

source = Path(sys.argv[1])


def rows(name):
    if source.is_dir():
        data = (source / (name + ".csv")).read_bytes()
    else:
        with ZipFile(source) as archive:
            data = archive.read("studies/g62/results/" + name + ".csv")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def require(test):
    if not test:
        raise ValueError("G62 input or model disagreement")


# G62 METHODS, downward 2% grade plus 0.05 g stop, X forward and -Y arm side.
def stop(label, m, track_half):
    kg, x, y, z = (float(m[key]) for key in ("kg", "X", "Y", "Z"))
    slope = math.hypot(1, .02)
    d = .02 + .05 * slope
    w = 9.80665 * kg / slope
    x, y = x + 24 + z*d, y - 24
    nr = w*(1-y/track_half)/2
    nb = w*(176-x)/374
    # All four patches required when a brake alone fails.
    low = max(5, nr-nb+5)
    high = min(nr-5, w-nb-5)
    factored = 1.5*nr*d
    limit = min(high, nr-factored/.2)
    require(low > limit)
    # The intact equal split must fit the full left and right patch grip intervals.
    for f, peak in ((factored/2, factored/2), (factored, factored)):
        left = (w-nr)*1.5*d/2/.6
        rb = max(5, (factored-f)/.2)
        require(max(low, f/.2, nr-nb+left) <= min(high, nr-rb, w-nb-left))
        require(peak >= left*.6)
    hull = ((-11-x)/187+y/track_half)/math.hypot(1/187, 1/track_half)
    print(f"{label} {kg:.3f} kg | RF contact lost hull margin {hull:.3f} mm")
    print(f"  RF brake lost needs RF >= {low:.3f} N yet <= {limit:.3f} N,"
          f" deficit {low-limit:.3f} N, rear-right grip >= {factored/(nr-low):.4f}")
    print(f"  Wheel torque intact / RR brake lost {factored*.075/2:.3f} /"
          f" {factored*.075:.3f} Nm, right brakes gone yaw {2*track_half*nr*d/1000:.3f} Nm")
    if label == "HG":
        front = (w-nb)/w
        left = sum(min(4/.012, 200*.2, .6*a*(w-nr)) for a in (front, 1-front))
        right = [min(4/.012, 200*.2, .2*a*nr) for a in (front, 1-front)]
        yaw = [(left*(track_half-y)-q*(track_half+y))/1000 for q in (sum(right), right[1])]
        print(f"  Passive 200 N follower yaw intact / RF failed {yaw[0]:.3f} / {yaw[1]:.3f} Nm")
        print(f"  Nominal follower at 50 N/mm and +/-1.3 mm, roller grip 0.20,"
              f" intact / RR failed {factored/.4+65:.2f} / {factored/.2+65:.2f} N")
    return nr-nb, nr


hg, = [r for r in rows("mass") if (r["bundle"], r["pose"]) == ("growth", "reach")]
low_relaxed, high_relaxed = stop("HG", hg, 229)
k, = [r for r in rows("Kmass") if r["pose"] == "sizing"]
stop("K", k, 243)
parts = {r["id"]: list(map(float, r["bounds"].split())) for r in rows("corner")}
t, p = parts["RF_tire"], parts["RF_roller"]
dx, dz = ((t[i]+t[i+3]-p[i]-p[i+3])/2 for i in (0, 2))
radii = (t[3]-t[0]+p[3]-p[0])/2
runout = rows("runout")
for model in ("HG", "K"):
    gaps = []
    clear = clashes = 0
    for row in runout:
        if row["path"] != model:
            continue
        g = math.hypot(dx+float(row["x"]), dz+float(row["z"]))-radii-float(row["radius_change"])
        require(abs(g-float(row["gap"])) < .00001)
        gaps.append(g)
        conflict = max(float(row["outer_support_mm3"]), float(row["face_mm3"])) > .00001
        clashes += conflict
        clear += abs(g) < .0001 and not conflict
    counts = [sum(g < -.0001 for g in gaps), sum(abs(g) <= .0001 for g in gaps),
              sum(g > .0001 for g in gaps)]
    require(counts == [39, 3, 39])
    print(f"{model} gap {min(gaps):.4f} to {max(gaps):.4f} mm, interference/tangent/open {counts},"
          f" support or face hits {clashes}/81, unobstructed tangencies {clear}/81")

# Evaluate the study's prying proxy. The assumed clearances provide no damping.
cheek = parts["RF_cheek"]
arm = -(cheek[1]+cheek[4])/2 - 197.8
cap = .5*math.pi*4.92*5.4*250/math.sqrt(3)
inertia = math.pi*(18**4-6.6**4)/64
cases = rows("reaction")
ok = []
for r in cases:
    n, g, s, share, preload = (float(r[k]) for k in
                               ("RF_load", "gap", "arrest_stroke", "share", "preload"))
    require(min(abs(n-b) for b in (low_relaxed, high_relaxed)) < 1e-5)
    q = 2*n*share*(1+g/s)
    tie = preload + q*arm/9
    vm = math.hypot(tie, math.sqrt(3)*q)/20.1
    web = q*(1+arm/49.225)/(18*1.5748)
    passed = vm <= 580 and tie <= cap and q*arm*9/inertia < 240 and web < 240
    require(abs(tie-float(r["tie_N"])) < 1e-4 and int(r["simultaneous"]) == passed)
    if passed:
        ok.append(preload)
require(len(cases) == 72 and ok == [0]*3)
floor = 3000 + low_relaxed*arm/9
require(floor > cap)
print(f"Keeper tie screens {len(ok)}/{len(cases)}, all at zero preload."
      f" With 3 kN preload and infinite stroke, lowest tie {floor:.1f} N vs strip proxy {cap:.1f} N.")
print("Digital comparisons only. Support, brake response and assembly remain unqualified.")
