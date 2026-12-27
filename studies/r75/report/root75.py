# SPDX-License-Identifier: MIT
"""Independent G74 installed station vs G75 angle and keeper tool envelopes."""
import csv
from math import asin, dist, sqrt
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut


def check(ok, label):
    if not ok:
        raise ValueError(label)


def volume(a, b, operation=BRepAlgoAPI_Common):
    op = operation(a.wrapped, b.wrapped)
    check(op.IsDone(), "Boolean")
    return sum(s.Volume() for s in cq.Shape.cast(op.Shape()).Solids())


def box(s):
    b = s.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax


def cylinder_faces(s, axis, radius):
    for f in s.Faces():
        if f.geomType() == "CYLINDER":
            c = BRepAdaptor_Surface(f.wrapped).Cylinder()
            if abs(c.Radius()-radius)<1e-6 and abs(c.Axis().Direction().Coord()[axis])>.999999:
                yield c.Location().Coord(), box(f)


def hits(probe):
    b = box(probe)
    return {k for k,a in bounds.items()
            if all(min(b[j+3],a[j+3])-max(a[j],b[j])>1e-6 for j in range(3))
            and volume(probe,parts[k])>1e-5}


g74, g75 = map(Path,sys.argv[1:])
with (g74/"installed.csv").open(newline="", encoding="utf-8") as f:
    inventory = list(csv.DictReader(f))
native = cq.Shape.importBrep(str(g74/"installed.brep")).Solids()
parts, bounds = {}, {}
for row, obj in zip(inventory,native,strict=True):
    name = row["id"]
    parts[name], bounds[name] = obj, box(obj)
    check(dist(bounds[name],list(map(float,row["extents"].split())))<2e-6, name)
    check(abs(obj.Volume()-float(row["mm3"]))<1e-4, name)
check(len(parts)==374, "installed count")
ref,stock = [cq.importers.importStep(str(g75/file)).val().Solids()
             for file in ("reference.step","root_study.step")]
check((len(ref),len(stock))==(60,4), "study counts")

for code in ("LF","LB","RF","RB"):
    side = 1 if code[0]=="L" else -1
    key = code+"_joined"
    housing = parts[code+"_housing"]
    a, = [q for q in ref if dist(box(q),bounds[key])<1e-5]
    b, = [q for q in stock if dist(box(q),bounds[key])<1e-5]
    check(a.isValid() and b.isValid(), key)
    check(volume(a,parts[key],BRepAlgoAPI_Cut)+volume(parts[key],a,BRepAlgoAPI_Cut)<1e-5,key)
    # Independently integrate the circular intrusion behind the opening.
    # R - sqrt(R^2-z^2) is the overhang at height z above the tangent.
    for angle, r in ((a,6.35),(b,9.525)):
        ((_,_,tangent),_), = cylinder_faces(angle,0,r)
        h = box(housing)[5]-tangent
        shoulder = r-sqrt(r*r-max(0,h)**2)
        result = volume(angle,housing)
        if angle is a:
            check(result<1e-5 and abs(tangent-107.30)<1e-5, "machined root")
        else:
            integral = r*h - (h*sqrt(r*r-h*h) + r*r*asin(h/r))/2
            check(abs(h-.875)<1e-5 and abs(result-60*integral)<1e-5, "stock root")
            check(volume(angle,housing.translate((0,side*6.5,-.50)))>.055, "partial drop")
            check(volume(angle,housing.translate((0,side*6.5,-1)))<1e-5, "drop")
    shield = parts[code+"_shield"]
    door = "W9_"+code[0]+("_nose_door" if code[1]=="F" else "_tail_door")
    for idx in (0,1):
        bolt = parts[code+"_tie"+str(idx)]
        ((x,_,z),extent), = cylinder_faces(bolt,1,5)
        face = max(abs(extent[1]),abs(extent[4]))

        def gauge(r, offset, length, dx=0):
            return cq.Solid.makeCylinder(r,length,(x+dx,side*(face+offset),z),(0,side,0))

        plain = gauge(6,0,35.1)
        check(abs(volume(plain,shield)-7.225663)<1e-5,"straight driver")
        nose, collar = gauge(3.175,0,14.78),gauge(5.84,14.78,20.32)
        check(hits(nose)=={door} and not hits(collar), "stepped tool path")
        check(abs(nose.distance(shield)-2.325)<1e-5, "bit radial clearance")
        # G75 maximum head gauge, perturbed laterally relative to shield.
        # Compare head alone to avoid attributing a shank hit to the head.
        for dx in (-.40,-.35,.35,.40):
            interference = volume(gauge(5.11,-6,6,dx),shield)
            check((interference>1e-5)==(abs(dx)>.39), "head seating")
        # Exclude head bearing face contact when measuring the radial gap.
        check(abs(gauge(5.11,-5.5,5,.35).distance(shield)-.04)<1e-5, "offset gap")

print("G74 374 bodies, four G75 reference angles match by bilateral cuts, R6.35 clears housings")
print(f"R9.525 hits 4/4 at {result:.6f} mm3 each, {shoulder:.5f} mm maximum root overhang")
print("After 6.5 mm outward, 0.5 mm drop still hits, 1 mm clears the root alone")
print("Straight D12 hits 8/8 shields. Stepped bit clears shields by 2.325 mm but hits 8/8 door paths")
print("D10.22 head only: 0.040 mm radial gap at 0.35 mm offset, binds at 0.40 mm")
print("Rigid gauges from the head face only. No socket engagement, counterhold or load qualification.")
