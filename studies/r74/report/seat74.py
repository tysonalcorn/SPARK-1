# SPDX-License-Identifier: MIT
"""L51 lower seat, key and collar sensitivity. Isolated rigid CAD only."""
from hashlib import sha256
from math import asin, degrees, radians, sin
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common


def require(ok, what):
    if not ok:
        raise ValueError(what)


def overlap(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    require(op.IsDone(), "intersection")
    return sum(s.Volume() for s in cq.Shape.cast(op.Shape()).Solids())


def cylinders(body):
    for face in body.Faces():
        if face.geomType() == "CYLINDER":
            cyl = BRepAdaptor_Surface(face.wrapped).Cylinder()
            x,y,_ = cyl.Location().Coord()
            if abs(x)+abs(y)<1e-6 and abs(cyl.Axis().Direction().Z())>.999999:
                b = face.BoundingBox()
                yield round(cyl.Radius(),6),round(b.zmin,6),round(b.zmax,6)


def key_half(body):
    # Opposing planar walls of the key/keyway in the lower journal region.
    ys = set()
    for face in body.Faces():
        b = face.BoundingBox()
        if face.geomType()=="PLANE" and b.zmax<824 and b.xmin>9 and b.ylen<1e-5:
            ys.add(round(b.ymin,6))
    require(len(ys)==2 and min(ys)==-max(ys), "key walls")
    return max(ys)


path = Path(sys.argv[1]) / "module51.step"
require(sha256(path.read_bytes()).hexdigest() ==
        "c1f79c542a5359764bf9fabaf5c06248739856a93de4166095e8d518b93d9caa", "module51")
# First six bodies in this exact exchange. No full assembly or tool clearance inferred.
tie, liner, beam, nut, washer, roof = cq.importers.importStep(str(path)).val().Solids()[:6]
require(all(q.isValid() for q in [tie,liner,beam,nut,washer,roof]), "invalid body")
for body, dims in [
    (tie, [(12.5,796,824),(19.4,824,829.5),(19.4,974.7,979.9),(13.5,979.9,985.5)]),
    (liner, [(12.75,807.5,823.5),(15.1,810,823.5)]),
    (beam, [(15.35,810,824)]), (nut,[(12.5,799.25,806.25)]),
    (washer,[(12.5,806.25,807.5)]), (roof,[(15,980.7,984.7)])]:
    require(set(dims) <= set(cylinders(body)), "seat geometry")
require(abs(tie.distance(liner)-.25)<1e-5, "journal")
require(abs(beam.distance(tie))<1e-5 and overlap(tie,beam)<1e-5, "seat")
print("Lower tie/liner and liner/beam radial gaps 0.250 mm each. Shoulder axial gap 0.")
# Relative key angle at first edge contact on the common nominal circular boundary.
limit = degrees(asin(key_half(tie)/12.5)-asin(key_half(washer)/12.5))
for sign in (-1,1):
    for angle in (1.63,1.65,2):
        w = washer.rotate((0,0,0),(0,0,1),sign*angle)
        v = overlap(tie,w)
        require((v>1e-5)==(angle>limit), "tab interference")
require(abs(v-.103983)<1e-5,"2 degree overlap")
print(f"Lower tab ideal half-angle {limit:.4f} deg, +/-1.63 clear, +/-1.65 bind, 2 deg {v:.6f} mm3")
# With fasteners removed, tilt the tie alone about the seated shoulder center.
# A directional shift normal to the seat is the geometric minimum to avoid edge contact.
theta = .1
rise = 19.4*sin(radians(theta))
for sign in (-1,1):
    angled = tie.rotate((0,0,824),(0,1,824),sign*theta)
    v = overlap(angled,beam)
    require(v>3.9 and overlap(angled,liner)<1e-5,"angular seat")
    for dz in (.033,.035):
        moved = angled.translate((0,0,dz))
        require((overlap(moved,beam)>1e-5)==(dz<rise),"shoulder edge")
        require(overlap(moved,liner)<1e-5 and overlap(moved,roof)<1e-5,"local clearance")
print(f"At +/-0.10 deg about Y, beam clash {v:.4f} mm3 despite free liner. Ideal lift {rise:.5f} mm.")
print("Local 0.033 mm lift binds, 0.035 mm clears beam, liner and roof with lower lock absent.")
for dz in (.80,.85):
    v = overlap(tie,roof.translate((0,0,-dz)))
    require(abs(v - (0 if dz==.80 else 23.775573))<1e-4, "roof witness")
print(f"Roof shoulder contact at 0.800 mm descent, {v:.4f} mm3 overlap at 0.850 mm.")
print("No thread, lock integrity, loaded movement, tooling or service qualification.")
