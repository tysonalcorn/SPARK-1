# SPDX-License-Identifier: MIT
"""S69 local carrier coupon registration and free rotation. No load or actuation."""
import csv
from itertools import product
from math import cos, sin, radians, hypot, asin, degrees
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

root = Path(sys.argv[1])


def require(ok, what):
    if not ok:
        raise ValueError(what)


def read(name, count):
    bodies = cq.importers.importStep(str(root / "exchange" / (name + ".step"))).val().Solids()
    require(len(bodies) == count and all(s.isValid() for s in bodies), name)
    return bodies


def cylinders(objects, low):
    result = []
    for body in objects:
        for face in body.Faces():
            if face.geomType() == "CYLINDER":
                cyl = BRepAdaptor_Surface(face.wrapped).Cylinder()
                if cyl.Radius() >= low:
                    require(abs(cyl.Axis().Direction().Z()) > .999999, "axis")
                    result.append(tuple(round(t, 6) for t in
                                        (*cyl.Location().Coord()[:2], cyl.Radius())))
    return sorted(result)


# Use rigid transforms on two bore end planes. A vertical sleeve projects
# as an ellipse in a tilted plane. Bound by its circumscribed radius.
def clearance(radius, xyz, angles):
    dx, dy, dz = xyz
    ax, ay, az = map(radians, angles)

    def rotate(x, y, z):
        x, y = x*cos(az)-y*sin(az), y*cos(az)+x*sin(az)
        x, z = x*cos(ay)+z*sin(ay), z*cos(ay)-x*sin(ay)
        return x, y*cos(ax)-z*sin(ax), y*sin(ax)+z*cos(ax)

    nx, ny, nz = rotate(0, 0, 1)
    worst = 0.0
    for y0, end in product((-6, 6), (-16, 16)):
        x, y, _ = rotate(0, y0, end)
        u, v = x + dx, y + dy - y0
        worst = max(worst, hypot(u, v, (u*nx + v*ny)/nz))
    corners = [rotate(x,y,z) for x,y,z in product((-12,34),(-14,14),(-16,16))]
    # S69 study allowances (0.18 radial, 0.15 shell), not measured tolerances.
    return min(radius-.18-3/nz-worst,
               16.85-max(abs(z+dz) for x,y,z in corners),
               18.85+dx+min(x for x,y,z in corners))


carrier = read("carrier", 26)
require(cylinders([carrier[15],carrier[20]], 2.5) == [(178,-6,3),(178,6,3)], "sleeves")
with (root / "out" / "coupon_fit.csv").open(newline="", encoding="utf-8") as f:
    table = {(float(r["bore"]),r["class"]):r for r in csv.DictReader(f)}

for bore in (7.2, 7.6):
    blank, = read(f"article{round(10*bore)}", 1)
    b = blank.BoundingBox()
    require(max(abs(u-v) for u,v in zip((b.xmin,b.xmax,b.ylen,b.zlen,b.zmin),
                                        (-12,34,28,32,0))) < 1e-5, "article size")
    require(cylinders([blank],3) == [(0,-6,bore/2),(0,6,bore/2)], "article holes")
    for mode,t,a,yaw in (("indexed",.15,.5,.5),("loose",.5,2,2),("yaw_loss",.15,.5,1.5)):
        axes = [(-v,0,v) for v in (t,t,t,a,a,yaw)]
        gaps = [clearance(bore/2, pose[:3], pose[3:]) for pose in product(*axes)]
        n = sum(g >= 0 for g in gaps)
        ref = table[bore,mode]
        require(n == int(ref["passes"]) and len(gaps) == int(ref["n"])
                and abs(min(gaps)-float(ref["minimum_mm"])) < 1e-7, mode)
        print(f"{bore:.1f} mm {mode} {n}/{len(gaps)}, limiting gap {min(gaps):+.4f} mm")

    # Independent post-insertion witness. Pivot about midpoint of the two
    # centrelines, keep all 25 carrier parts fixed, no friction or preload.
    article = blank.translate((178,0,-16))
    nominal_limit = degrees(2*asin((bore/2-3)/12))
    for angle in (-7,7,8):
        pose = article.rotate((178,0,0),(178,0,1), angle)
        gaps = [pose.distance(body) for body in carrier[:-1]]
        expected = bore/2-3-12*sin(radians(abs(angle)/2))
        require(abs(min(gaps)-max(0,expected)) < 1e-5, "angular witness")
        if expected < 0:
            require(all(pose.intersect(carrier[j]).Volume() > 1 for j in (15,20)), "sleeve overlap")
    print(f"{bore:.1f} mm centered sleeve yaw limit +/-{nominal_limit:.3f} deg")
print(f"7.6 mm coupon clears at +/-7 deg, end at X+34 shifts +/-{34*sin(radians(7)):.3f} mm")
print("Both sleeves interfere at 8 deg. Fit counts are deterministic grid cases only.")
# Every pin assembly including its sleeve can move as one rigid group in
# a larger tine bore. Test one feasible pair of endpoint displacements.
fork=carrier[13]
bores=[tuple(round(t,6) for t in (*c.Location().Coord()[:2], c.Radius())) for f in fork.Faces() if f.geomType()=="CYLINDER" for c in [BRepAdaptor_Surface(f.wrapped).Cylinder()] if abs(c.Axis().Direction().Z())>.999999]
assert bores.count((178,-6,3.3)) == bores.count((178,6,3.3)) == 2
assert abs(fork.BoundingBox().zlen-40)<1e-6
assert abs(carrier[15].BoundingBox().zlen-40.4)<1e-6
print("Sleeves are 0.40 mm longer than the fork depth. No washer preload across the fork assumed.")
a=radians(10)
probe=article.rotate((178,0,0),(178,0,1),degrees(a))
groups=[]
for y,start in [(-6,15),(6,20)]:
    off=(-y*sin(a),y*(cos(a)-1))
    dist=hypot(*off)
    dx,dy=[u*.28/dist for u in off]
    shifted=[t.translate((dx,dy,0)) for t in carrier[start:start+5]]
    assert abs(shifted[0].distance(fork)-.02)<1e-6
    assert abs(shifted[0].distance(probe)-(.8+.28-dist))<1e-6
    assert all(t.distance(b) > 1e-5 for t in shifted for b in carrier[:15])
    groups.append(shifted)
assert all(a0.distance(b)>1e-5 for a0 in groups[0] for b in groups[1])
assert all(probe.distance(b)>1e-5 for b in carrier[:15]+groups[0]+groups[1])
print(f"7.6 mm article, pin groups floating 0.28 mm each, 10 deg pose clears. End shifts {34*sin(a):.3f} mm.")
print("Clear static witness only. Load transfer, deformation, retention and insertion sequence are separate.")
