# SPDX-License-Identifier: MIT
"""Independent EE75 winding, tolerance and local lateral retention witnesses."""
import csv
from math import asin, pi, sqrt, tau
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GeomConvert import GeomConvert_BSplineSurfaceToBezierSurface


def check(ok, what):
    if not ok:
        raise ValueError(what)


root = Path(sys.argv[1])


def table(name):
    with (root/"tables"/(name+".csv")).open(encoding="utf-8",newline="") as f:
        data = list(csv.DictReader(f))
    check(all(r["release"]=="0" for r in data),name)
    return data


lead, cap1, cap2, top, bottom = cq.importers.importStep(str(root/"stow.step")).val().Solids()
check(all(s.isValid() for s in [lead,cap1,cap2,top,bottom]),"solid validity")
spec, = table("winding")
length, od, turns, pitch, tail, boot, cap = (float(spec[k]) for k in
    ("length","assumed_OD","turns","pitch","tail","boot","cap_OD"))
radius = sqrt(((length-2*(tail+boot))/turns)**2-pitch**2)/tau
check(abs(radius-float(spec["R"]))<1e-6,"helix radius")
check(abs(lead.BoundingBox().zlen-2*radius-od)<.001,"diameter")
for c in cap1,cap2:
    check(abs(c.Volume()-pi*cap**2*boot/4)<.001,"boot envelope")

# Read the two combs directly from their planar inside cheeks. Each slot
# corresponds to a maximum or minimum in the cable's Z coordinate.
def slots(keeper):
    edges = sorted(b.ymin for face in keeper.Faces()
                   if (b:=face.BoundingBox()).ylen<1e-6 and abs(b.zlen-12)<1e-6)
    return list(zip(edges[::2],edges[1::2],strict=True))


high,low = slots(top),slots(bottom)
centres = sorted((a+b)/2 for a,b in high+low)
check((len(high),len(low))==(2,3) and
      all(abs(b-a-pitch/2)<1e-6 for a,b in zip(centres,centres[1:])),"comb spacing")
widths = [b-a for a,b in high+low]
depth = [b.xlen for face in top.Faces()
         if (b:=face.BoundingBox()).ylen<1e-6 and abs(b.zlen-12)<1e-6]
check(all(abs(t-10)<1e-6 for t in depth),"cheek depth")
margins = {}
for row in table("slot_math"):
    w,d,y = (float(row[k]) for k in ("width","diameter","offset"))
    check(all(abs(t-w)<1e-6 for t in widths),"slot")
    drift = pitch/tau*asin((max(depth)+d)/(2*radius))
    margin = (w-d)/2 - drift - abs(y)
    check(abs(margin-float(row["calc_margin"]))<1e-7,"winding allowance")
    if y==2:
        margins[d] = margin
print(f"5 valid solids, assumed length {length:g} mm, helix R {radius:.4f} mm, {turns:g} turns")
print("2 mm axial error, diameter:margin mm", " ".join(f"{d:g}:{margins[d]:+.4f}" for d in sorted(margins)))

# Recheck two displaced jacket cases against both installed combs.
record = {r["test"]:r for r in table("stow_fit")}
for shift in (2,2.5):
    v = []
    for comb in (top,bottom):
        common = BRepAlgoAPI_Common(lead.translate((0,shift,0)).wrapped,comb.wrapped)
        check(common.IsDone(),"Boolean")
        v.append(sum(s.Volume() for s in cq.Shape.cast(common.Shape()).Solids()))
    ref = record[f"lead_shift_{shift}"]
    check(abs(sum(v)-float(ref["mm3"]))<.001 and sum(a>1e-5 for a in v)==int(ref["hits"]),"comb overlap")
    print(f"Jacket Y +{shift:g} mm, total two-comb interference {sum(v):.3f} mm3")

# Is the loose coil captured along X? Translation in X preserves the YZ
# projection. Bound the exported spline face by positive-weight Bezier control
# hulls, requiring every patch reaching a comb tooth to fit one open slot.
upper,lower = top.BoundingBox().zmin,bottom.BoundingBox().zmax
j = lead.BoundingBox()
check(j.zmax<upper+12 and j.zmin>lower-12,"backplates")
for piece in (cap1,cap2,*[f for f in lead.Faces() if f.geomType()!="BSPLINE"]):
    b = piece.BoundingBox()
    check(lower < b.zmin <= b.zmax < upper,"free ends")
skin, = [f for f in lead.Faces() if f.geomType()=="BSPLINE"]
surf = BRepAdaptor_Surface(skin.wrapped).BSpline()
a,b,c,d = surf.Bounds()
for i in range(1,8):
    surf.InsertUKnot(a+(b-a)*i/8,surf.UDegree(),1e-10,False)
for i in range(1,160):
    surf.InsertVKnot(c+(d-c)*i/160,surf.VDegree(),1e-10,False)
patches = GeomConvert_BSplineSurfaceToBezierSurface(surf)
gaps = []
for i in range(1,patches.NbUPatches()+1):
    for k in range(1,patches.NbVPatches()+1):
        patch = patches.Patch(i,k)
        values = [(patch.Pole(u,v).Y(),patch.Pole(u,v).Z(),patch.Weight(u,v))
                  for u in range(1,patch.NbUPoles()+1) for v in range(1,patch.NbVPoles()+1)]
        ys,zs,weights = zip(*values)
        check(min(weights)>0,"rational weights")
        for reaches,openings in ((max(zs)>=upper,high),(min(zs)<=lower,low)):
            if reaches:
                gaps.append(max(min(min(ys)-left,right-max(ys)) for left,right in openings))
check(min(gaps)>1.44,"projected slot separation")
for body in (lead,cap1,cap2):
    check(body.BoundingBox().xmin+125>max(top.BoundingBox().xmax,bottom.BoundingBox().xmax),"exit")
print(f"Rigid coil and caps can translate +125 mm in X past both guides, Y slot bound {min(gaps):.3f} mm")
print("Five local bodies only. No credit for external restraint, cable strain, bending life or operation.")
