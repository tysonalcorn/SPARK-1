# SPDX-License-Identifier: MIT
"""R52 frozen. Independent numerical screens only. CadQuery 2.7, NumPy and SciPy."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from math import atan, cos, degrees, hypot, pi, sin, sqrt
from pathlib import Path
from zipfile import ZipFile

import cadquery as cq
import numpy as np
from scipy.optimize import brentq, linprog

default = Path(__file__).resolve().parents[1] / "G48"
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("source", nargs="?", type=Path, default=default,
                 help="extracted G48 root or G48 archive")
root = cli.parse_args().source
zipper = ZipFile(root) if root.is_file() else None


def read(file):
    name = "studies/g48/results/" + file
    return zipper.read(name) if zipper else (root / name).read_bytes()


def rows(name):
    return list(csv.DictReader(StringIO(read(name + ".csv").decode("utf-8-sig"))))


def ledger():
    # Reconstruct signed first moments, using individual new metal, cowls and pins.
    old = rows("replace_mass")[:2]
    new = rows("hardware_mass") + rows("cover_mass") + rows("pin_mass")
    total = sum(float(r["kg"]) * np.array([1.] + [float(r[k]) for k in "xyz"])
                for r in old + new)
    p = np.r_[total[0], total[1:] / total[0]]
    poses = {r["pose"]: tuple(float(r[i]) for i in ("kg", "x", "y", "z"))
             for r in rows("mass")}
    np.testing.assert_allclose(p, poses["park"], atol=.0001)
    print("Park kg, xyz mm", np.round(p, 5))
    return poses


def installed():
    raw = read("vehicle.brep")
    names = [r["id"] for r in rows("vehicle")]
    v = dict(zip(names, cq.Shape.importBrep(BytesIO(raw)).Solids(), strict=True))
    assert len(v) == len(names)
    print("Installed bodies", len(v), "BREP sha256", sha256(raw).hexdigest())
    return v


def witness(v):
    for tag, s in [("L", 1), ("R", -1)]:
        plate, bolt, stub = [v[tag + "backup_" + k] for k in ("plate", "inboard", "stub")]
        wall = v[tag + "wall"]
        def slide(a, b, d):
            return a.translate((0, d*s, 0)).intersect(b).Volume()
        hits = [slide(plate, wall, .05), slide(bolt, plate, .05), slide(stub, wall, -.05)]
        assert min(hits) > 1
        # Smooth fastener gauges cannot simulate the male/female thread load path.
        assert slide(stub, bolt, 1) < .00001
        print(tag, "plate/wall, bolt/plate, flange/wall volumes at 0.05 mm", np.round(hits, 3))
    load = 1670.
    beam = 1.5*(12000+1.5*load*99/20)*26.3/(40*6**2)
    print("1670 N full M12 share, gross and net-width strip MPa",
          round(beam, 2), round(beam*40/(40-13.2), 2))
    for side, s, y in [("D", 1, 220), ("U", -1, 250)]:
        floor = v[side+"_floor"]
        sled = v[side+"_sled"].rotate((0, s*y, 214), (1, s*y, 214), s*.35)
        overlaps = [sled.translate((0, 0, h)).intersect(floor).Volume() for h in (.25, .55)]
        assert overlaps[0] > 1 and overlaps[1] < .00001
        loss = min(float(r["edge"]) for r in rows("transfer")
                   if r["side"] == side and r["loss"] == "common")
        print(side, "sled/floor at +0.35 deg, lift 0.25/0.55 mm", np.round(overlaps, 3),
              "common support loss mm", round(loss, 3))
    bb = [p.BoundingBox() for p in v.values()]
    print("Outer Y bounds mm", round(min(b.ymin for b in bb), 3),
          round(max(b.ymax for b in bb), 3))


def floor(v, poses):
    # Lose only the right tire, then separately omit its drive body too.
    # Opposite diagonal tires have equal low extrema. Shift Z to place both
    # tread edges on one rigid plane, instead of allowing their penetration.
    for side, sign, adjacent in [("fore", 1, ("Lfore", "Raft")), ("aft", -1, ("Laft", "Rfore"))]:
        nx, ny = sign*236/hypot(236,189), -189/hypot(236,189)
        k = "R" + side + "_body"
        a = nx*38.2 - ny*224.2
        def z(part, angle):
            return v[part].rotate((-13,0,0), (-13-ny,nx,0), degrees(angle)).BoundingBox().zmin
        def height(part, angle):
            return z(part, angle) - z(adjacent[0]+"_tread", angle)
        target = atan(7.8/a)
        assert abs(height(adjacent[1]+"_tread", target)) < .001
        # Check that gravity can drive this roll in the park +24 mm adverse offset.
        m,x,y,h = poses["park"]
        d = (x+13+24*sign)*nx + (y-24)*ny
        assert d > 0
        for name in (k, "Rwall"):
            touch = brentq(lambda t: height(name, t), 0, .14)
            crush = -height("Rbackup_HTH", touch)
            descent = d*sin(touch)+h*(1-cos(touch))+z(adjacent[0]+"_tread", touch)
            print(side, name, "height at study angle, contact deg, roller compression, CG fall mm",
                  np.round([height(name,target), degrees(touch), crush, descent], 4))


def friction(poses):
    # Test exact requested deceleration, no yaw and no lateral translation.
    # Maximum brake force alone does not imply every smaller force is feasible.
    sx = np.array([-1,-1,1,1])
    sy = np.array([-1,1,-1,1])
    A = np.zeros((48,8))
    for j in range(48):
        a = pi*(2*(j//4)+1)/12
        A[j,j%4], A[j,4+j%4] = cos(a), sin(a)
    paired = [0,0]
    different = []
    passed = 0
    for r in rows("authority"):
        m,x,y,h = poses[r["case"]]
        bias, mu, alpha = (float(r[k]) for k in ("shift","mu","lateral"))
        x += bias
        y -= bias
        P = 0 if r["case"] == "park" else 22.2
        w = m*9.80665
        f = .02+.05*int(r["stop"])
        nx = .5 + sx*(x+13+h*f+1219*P/w)/378
        traction = mu*w*nx*(.5+sy*y/472)
        bounds = [(0, 0 if str(i) in r["lost"] else 23.6/.0675) for i in range(4)]
        bounds += [(-alpha*q, alpha*q) for q in traction]
        M = np.vstack((np.repeat(np.eye(2),4,axis=1),np.r_[236*sy-y,189*sx-13-x]))
        demand = [w*f+P,0,P*(-263-y)]
        solution = linprog(np.zeros(8),A,np.tile(traction*cos(pi/12),12),M,demand,
                           bounds=bounds,method="highs")
        assert solution.status in (0,2)
        passed += solution.success
        if not alpha and r["lost"] in ("02","13"):
            paired[0] += solution.success
            paired[1] += 1
        if solution.success != bool(int(r["possible"])):
            different.append(tuple(r[k] for k in ("case","shift","mu","lateral","stop","lost")))
    print("Exact-demand passes", passed, "one-sided loss without side force", paired,
          "disagreements with capacity", different)


def obstacle(poses):
    # Four reactions satisfying both moment balances. Minimize the largest
    # corner, then put the full compatible load on the leading right wheel.
    peak = []
    for r in rows("distribution"):
        m,x,y,_ = poses[r["pose"]]
        b,drag,step,gap = (float(r[q]) for q in ("bias","drag","h","gap"))
        front,right = .5+(x+13+b)/378,.5+(abs(y)+b)/472
        minimum = max(front/2,right/2,front+right-1)
        radius = .0675
        h = radius+step/1000-sqrt(radius**2-(gap/2000)**2)
        def torque(q):
            return 1.5*m*9.80665*(q*sqrt(2*radius*h-h*h)+radius*drag)
        assert abs(torque(min(front,right))-float(r["rigidNm"]))<1e-4
        peak.append((torque(minimum),torque(min(front,right)),r["pose"],b,drag,step,gap))
    print("Lip demands above 23.6 Nm, best and concentrated",
          sum(t[0]>23.6 for t in peak), sum(t[1]>23.6 for t in peak), "of", len(peak))
    print("Largest lower bound Nm, concentrated Nm, pose, bias, drag, step, gap",max(peak))


if __name__ == "__main__":
    p = ledger()
    obstacle(p)
    friction(p)
    vehicle = installed()
    witness(vehicle)
    floor(vehicle, p)
