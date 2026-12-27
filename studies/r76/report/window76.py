# SPDX-License-Identifier: MIT
"""G76 finished windows. Usage: window76.py G76_OUT [G74_RESULTS]."""
import csv
from hashlib import sha256
from math import asin, degrees, dist, radians, sin, sqrt
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common


def check(ok, label):
    if not ok:
        raise ValueError(label)


def rows(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def overlap(a,b):
    op = BRepAlgoAPI_Common(a.wrapped,b.wrapped)
    check(op.IsDone(),"intersection")
    return sum(c.Volume() for c in cq.Shape.cast(op.Shape()).Solids())


def box(q):
    b = q.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax


def centers(solid,radius):
    data = []
    for f in solid.Faces():
        if f.geomType()=="CYLINDER":
            c = BRepAdaptor_Surface(f.wrapped).Cylinder()
            if abs(c.Radius()-radius)<1e-6 and abs(c.Axis().Direction().Y())>.999999:
                data.append((c.Location().X(),c.Location().Z()))
    return sorted(data)


def frozen(path, digest):
    check(sha256(path.read_bytes()).hexdigest()==digest,path.name)


base = Path(sys.argv[1])
windows = cq.importers.importStep(str(base/"window.step")).val().Solids()
reg = [r for r in rows(base/"angle_registration.csv") if r["version"]=="finished_window"]
check(len(windows)==4 and len(reg)==112, "window count")
errors = rows(base/"frame_pin_error.csv")
previous = {}
if len(sys.argv)==3:
    old = Path(sys.argv[2])
    frozen(old/"installed.brep","13379c043cd49d77d359cbf524b79c0bafc1cda33b48c45aa8143995ae6f2476")
    frozen(old/"installed.csv","106a5280e1aede88726cfe17cd66dbcda1280cb639227e6c27e2037bd2938d21")
    native = cq.Shape.importBrep(str(old/"installed.brep")).Solids()
    for r,q in zip(rows(old/"installed.csv"),native,strict=True):
        check(dist(box(q),list(map(float,r["extents"].split())))<2e-6,r["id"])
        previous[r["id"]] = q
    check(len(previous)==374,"G74 count")

# G74 study gauge dimensions, mm. Only the projecting rectangular neck can
# enter the aperture, the flange contacts its outside face. These constants
# are a local CAD challenge, not vendor manufacturing tolerances.
n_hits = nominal = 0
for w in windows:
    check(w.isValid(), "invalid STEP")
    x0,y0,_,x1,y1,_ = box(w)
    x = (x0+x1)/2
    side = 1 if y0>0 else -1
    code = ("L" if side==1 else "R")+("F" if x>0 else "B")
    throat = cq.Solid.makeBox(60,128.3,76,(x-30,86.2 if side==1 else -214.5,29))
    corners = centers(w,1.5875)
    check(len(corners)==2 and abs(corners[1][0]-x-29.9125)<1e-6,"corner")
    # Equal X and Z offset t. Solve the first contact of a sharp housing
    # corner with the window arc, rather than comparing box dimensions.
    u,v = x+30-corners[1][0],105-corners[1][1]
    limit = (sqrt(2*1.5875**2-(u-v)**2)-u-v)/2
    cuts = [r for r in reg if r["station"]==code]
    check(len(cuts)==28,"station rows")
    for r in cuts:
        dx,out,dz = (float(r[k]) for k in ("dx","outward","dz"))
        offset = (dx,side*out,dz)
        vol = overlap(w,throat.translate(offset))
        check(abs(vol-float(r["overlap"]))<1e-4 and (vol>1e-5)==bool(int(r["hit"])),code)
        if previous:
            actual = previous[code+"_housing"]
            check(abs(vol-overlap(w,actual.translate(offset)))<1e-4,"G74 comparison")
        n_hits += vol>1e-5
        nominal += dx==0 and dz<=0 and vol<1e-5
    for sign in (-1,1):
        for t in (limit-.01,limit+.01):
            clash = overlap(w,throat.translate((sign*t,side*.05,t)))
            check((clash>1e-5)==(t>limit),"diagonal bracket")

    # Round seat and X-relieved seat. Horizontal relief cannot absorb Z error.
    pockets = centers(w,3.025)
    check(len(pockets)==3,"pin pockets")
    px = [pockets[0][0],(pockets[1][0]+pockets[2][0])/2]
    pitch = px[1]-px[0]
    check(abs(pitch-78)<1e-6 and abs(sum(px)-2*x)<1e-6,"pilot pitch")
    slack = [float(r["radial_nominal"]) for r in errors if r["corner"]==code
             and r["gauge"]=="frozen" and float(r["dx"])==0]
    check(len(slack)==2 and max(abs(z-.0025) for z in slack)<1e-6,"housing pin")
    radius = 3-slack[0]
    budget = 2*(3.025-radius+slack[0])
    drift = pitch*sin(radians(.05))
    check(drift>budget,"opposite vertical pilot errors")
    for angle in (-.05,.05):
        rotate = ((x,0,75),(x,1,75),angle)
        check(overlap(w,throat.rotate(*rotate))<1e-5,"throat clocking")
        for i,axis in enumerate(px):
            pin = cq.Solid.makeCylinder(radius,10,(axis,side*210,75),(0,side,0))
            check(overlap(w,pin.rotate(*rotate))>1e-5,"pilot clash")
            if previous:
                orig = previous[code+"_pin"+str(i)]
                check(abs(orig.distance(actual)-slack[i])<1e-6,"original pilot gap")
                check(overlap(w,actual.rotate(*rotate))<1e-5,"G74 housing")
                check(overlap(w,orig.rotate(*rotate))>1e-5 and
                      overlap(actual.rotate(*rotate),orig)>1e-5,"G74 pilots")
check((n_hits,nominal)==(28,52),"path counts")
print("4 finished windows, 52 nominal housing poses clear, 28/60 offset cases bind")
print(f"Equal X and upward Z shift: first housing corner contact {limit:.5f} mm each")
print(f"At +/-0.05 deg about Y, housing clears but pilot Z mismatch {drift:.5f} > {budget:.5f} mm")
print(f"Parallel bore nominal upper bound {degrees(asin(budget/pitch)):.5f} deg, no process margin")
if previous:
    print("Optional G74 installed geometry matches 112 housing overlaps within 0.0001 mm3 and both fixed-pin fault directions")
print("Rigid gauge study only. Actual chamfers, bore limits, locking, strength and service unqualified.")
