"""Load-path sensitivities for a blocked, isolated head. No motion or hardware I/O."""
from pathlib import Path
from itertools import product
from math import sqrt, hypot, radians
import csv
import io
import zipfile

import numpy as np

D = Path(__file__).resolve().parent
SRC = D.parents[1] / "l8" / "native" / "C7B.zip"
G, E = 9.80665, 68300.
# Signed vertical multipliers are total effective load, not added to gravity.
CASES = [("gravity", 1, 0, 0), ("touch", 1, 0, 20), ("shock", 2, 1, 0),
         ("exception", 4.5, 4.5, 0), ("reverse", -4.5, 4.5, 0)]
THETA = np.deg2rad(np.arange(1440)*.25)
AZ = np.column_stack((np.cos(THETA), np.sin(THETA)))
SIZE = (5.2, 20., 5., 980.)
PITCH = (2.45, 31., -4., 1040.)
GUARD = (193.2, 0., 1054.7)


def emit(file, data):
    with (D / file).open("w", newline="") as out:
        w = csv.DictWriter(out, data[0].keys(), lineterminator="\n")
        w.writeheader()
        for r in data:
            w.writerow({k: round(v, 6) if isinstance(v, (float, np.floating)) else v
                        for k, v in r.items()})


def ledgers():
    with zipfile.ZipFile(SRC) as z:
        table = list(csv.DictReader(io.StringIO(z.read("home.csv").decode())))
    for name, bound, select, reserve in [
        ("head", SIZE, table, 489), ("pitch", PITCH, [r for r in table if r["frame"] == "P"], 169)]:
        mass = sum(float(r["gram"]) for r in select)
        cp = [sum(float(r[k])*float(r["gram"]) for r in select)/mass for k in "xyz"]
        if name=="head":
            with (D.parent / "cad" / "register.csv").open() as f:
                mass += sum(float(r["change_g"]) for r in csv.DictReader(f) if r["owner"]=="head")
            # Use the specified design CG for the comparison, not the bare baseline centroid.
        assert mass+reserve < 1000*bound[0]
        print(name, "adjusted g", round(mass, 4), "baseline centroid", [round(x, 4) for x in cp])


def reaction(case, system, z):
    _, v, h, tool = case
    m, x, y, height = system
    W = v*G*m
    H = h*G*m + tool
    p = GUARD if tool else (x, y, height)
    # Columns are constant, cos(theta), sin(theta). Resultant C and first moments C*x, C*y.
    B = np.array([[W, 0, 0], [W*x, H*(p[2]-z), 0], [W*y, 0, H*(p[2]-z)]])
    return B, H, p


def solve(xy, k, B):
    A = np.column_stack((np.ones(len(xy)), xy))
    M = np.diag(k) @ A
    r = M @ np.linalg.solve(A.T @ M, B)
    assert np.max(abs(A.T @ r-B)) < 1e-7
    # Continuous direction extrema, signed normal reactions. Positive is compression.
    amplitude = np.hypot(r[:, 1], r[:, 2])
    return r[:, 0]-amplitude, r[:, 0]+amplitude


def deck():
    data = []
    for c in CASES:
        B, H, p = reaction(c, SIZE, 875.)
        M8 = list(product((-62, 62), (-136, 138)))
        M5 = list(product((-49, 49), (-136, 138)))
        for ratio in (0, .1, 1.):
            xy = M8+M5 if ratio else M8
            for lost in range(-1, len(xy)):
                ids = [j for j in range(len(xy)) if j != lost]
                k = [1 if j < 4 else ratio for j in ids]
                lo, hi = solve(np.array([xy[j] for j in ids]), k, B)
                T = max(0., -min(lo))
                station = xy[ids[np.argmin(lo)]] if T else "-"
                data.append(dict(case=c[0], M5_relative_k=ratio, lost_xy=xy[lost] if lost >= 0 else "-",
                                 vertical_N=B[0,0], lateral_N=H, peak_uplift_N=T, station=station,
                                 example_double_pry_N=2*T, peak_compression_N=max(0., max(hi))))
    emit("deck-loss.csv", data)
    for c in CASES:
        print(c[0], "max uplift, M8 lost at backup stiffness 0/10/100%",
              [round(max(d["peak_uplift_N"] for d in data if d["lost_xy"] in M8
                         and d["case"] == c[0] and d["M5_relative_k"] == ratio), 3)
               for ratio in (0, .1, 1.)])


def stays():
    stations = list(product((-76, 76), (-111, 111)))
    data = []
    # Deliberately apply pitch payload at the lower stay plane, including its full tipping arm.
    for c in CASES:
        B, H, p = reaction(c, PITCH, 883.)
        for lost in range(-1, 4):
            xy = np.array([x for j, x in enumerate(stations) if j != lost])
            lo, hi = solve(xy, np.ones(len(xy)), B)
            N = max(max(hi), -min(lo))
            # Equal shear stiffness plus torsion about remaining pattern centroid.
            q = xy.mean(axis=0)
            a = xy-q
            J = np.sum(a*a)
            torsion = H*np.array([q[1]-p[1], p[0]-q[0]])
            V = max(np.linalg.norm(H*np.eye(2)/len(xy) +
                    np.outer([-y, x], torsion)/J, 2) for x, y in a)
            # Weak strip extrapolated over the full length. Treat half-lap centroids as 6 mm apart.
            l, t, w = 97.7, 6., 12.-4.4
            area, I = w*t, w*t**3/12
            M = V*l + 6*N
            stress = N/area + M*t/(2*I)
            delta = V*l**3/(3*E*I) + (6*N)*l*l/(2*E*I)
            axial = N*l/(E*area)
            pair = hypot(N, V)/2 + M/12
            data.append(dict(case=c[0], lost_xy=stations[lost] if lost >= 0 else "-",
                             max_tension_N=max(0.,-min(lo)), max_compression_N=max(0.,max(hi)),
                             shear_N=V, weak_strip_MPa=stress, strip_axial_mm=axial,
                             cantilever_drift_mm=delta, splice_per_cap_N=pair))
    emit("stay-loss.csv",data)
    for c in CASES:
        a = [r for r in data if r["case"] == c[0] and r["lost_xy"] != "-"]
        print(c[0], "one stay lost", [round(max(r[k] for r in a), 4) for k in list(a[0])[2:]])


def bearings():
    # Compare separately supported paths. No torque from the servo or load-sharing credit.
    data, locks, impact = [], [], []
    def rate(case, item, model, radial, axial, c0):
        fr = abs(radial)
        fa = abs(axial)
        P0 = np.maximum(fr, .6*fr+.5*fa)
        peak = np.max(P0)
        data.append(dict(case=case[0], station=item, comparator=model,
                         radial_max_N=np.max(fr), axial_max_N=np.max(fa),
                         equivalent_static_N=peak, C0_N=c0, ratio_if_loaded=c0/peak if peak else "-"))
    for c in CASES:
        B, H, p = reaction(c, PITCH, 954.)
        W = B[0,0]
        fx, fy = (AZ*H).T
        dx, dy, dz = p[0]-37, p[1], p[2]-954
        # About pitch center (37,0,954). Assume one park shoulder carries the pitch moment.
        mx = -PITCH[2]*W - dz*fy
        my = (PITCH[1]-37)*W + dz*fx
        mz = dx*fy - dy*fx
        nx, nz = -13*my/(13**2+8**2), -8*my/(13**2+8**2)
        assert np.max(abs(my+13*nx+8*nz)) < 1e-7
        # Lock force at fork y=-66. Assume either bearing could take all axial demand.
        for sign in (-1,1):
            rx = (-(fx+nx) + sign*(mz+66*nx)/65.5)/2
            rz = (W-nz - sign*(mx-66*nz)/65.5)/2
            rate(c, "pitch "+str(sign), "6800DD", np.hypot(rx,rz), fy, 840.)
        peak = np.max(abs(my))
        # External fixture proposal only. No extra installed CAD. One restraint engaged at a time.
        locks.append(dict(case=c[0], pitch_Nm=peak/1000, shoulder_N=peak/hypot(8,13),
                          ideal_stop_N=peak/16))
        # One ideal unpreloaded cantilever takes one downward pitch arrest.
        length = 194-119.5
        for x, (material, modulus, depth) in product((-65,65),
                (("6061",E,16),("17-4",196000.,16),("17-4",196000.,24))):
            I = 8*depth**3/12
            k = 3*modulus*I/length**3
            R = abs(x-37)
            driving = peak/R
            # Constant moment over a small turn, from rest, no damping.
            F = driving+sqrt(driving**2+2*k*driving*.10)
            disp = F/k
            assert abs(F*disp/2-driving*(.10+disp)) < 1e-6
            impact.append(dict(case=c[0], pad_x=x, material=material, depth=depth,
                               arm_mm=R, equivalent_N=driving, stiffness_N_mm=k,
                               spring_peak_N=F, flex_mm=disp, stress_MPa=F*length*depth/(2*I),
                               average_MPa=F/25, pitch_deg=np.rad2deg((.10+disp)/R),
                               flex_screen="over" if disp>.25 else "within"))
        # Yaw proxy uses the full head including fixed masses. Counter-torque must be external.
        _, H, p = reaction(c, SIZE, 878.5)
        W = SIZE[0]*G*c[1]
        for belt in (0, 100):
            for z, other in ((901.5,878.5), (878.5,901.5)):
                # Triangle bound includes separately aligned radial belt resultant at Z916.
                Fr = (abs(W)*hypot(*SIZE[1:3])+abs(p[2]-other)*H+abs(916-other)*belt)/23
                rate(c, f"yaw Z{z} belt {belt}", "6808DD", Fr, W, 5550.)
    for belt in (50, 100, 150):
        for z, other in ((890,896),(896,890)):
            rate(("belt only",), f"pinion Z{z} belt {belt}", "626DD",
                 belt*(916-other)/6, 0., 885.)
    emit("bearing-loads.csv",data)
    emit("lock-loads.csv",locks)
    emit("arrest.csv",impact)
    for c in CASES:
        print(c[0], "min static ratios pitch,yaw",
              [round(min(d["ratio_if_loaded"] for d in data if d["case"]==c[0]
                         and d["comparator"]==model),3) for model in ("6800DD","6808DD")])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    ledgers()
    deck()
    stays()
    bearings()
