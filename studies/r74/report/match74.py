# SPDX-License-Identifier: MIT
"""G73 native station vs S69 mapping, STEP angles and recorded access scope."""
import csv
import math
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def table(path):
    with path.open(encoding="utf-8", newline="") as src:
        rows = list(csv.DictReader(src))
    require(all(row["release"] == "0" for row in rows), path.name)
    return rows


def bounds(body):
    b = body.BoundingBox()
    return b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax


def cut(a,b):
    op = BRepAlgoAPI_Cut(a.wrapped,b.wrapped)
    require(op.IsDone(), "incomplete difference")
    return sum(q.Volume() for q in cq.Shape.cast(op.Shape()).Solids())


def bores(part, radius, axis):
    for f in part.Faces():
        if f.geomType() == "CYLINDER":
            c = BRepAdaptor_Surface(f.wrapped).Cylinder()
            if abs(c.Radius()-radius)<1e-6 and abs(c.Axis().Direction().Coord()[axis])>.999999:
                yield c.Location().Coord(), bounds(f)


def separation(a,b):
    # Minimum distance of enclosing boxes bounds the gap between trimmed faces below.
    return math.hypot(*(max(0,a[j]-b[j+3],b[j]-a[j+3]) for j in range(3)))


g, s = map(Path,sys.argv[1:])
original = table(g/"basis/station.csv")
parts = cq.Shape.importBrep(str(g/"basis/station.brep")).Solids()
native = {}
for rec, part in zip(original,parts,strict=True):
    key = rec["id"]
    native[key] = part
    require(part.isValid() and abs(part.Volume()-float(rec["mm3"]))<1e-5, key)
    require(math.dist(bounds(part),list(map(float,rec["extents"].split())))<2e-6,key)

order = table(s/"out/order73.csv")
stages = table(s/"out/stages.csv")
require(set(native)=={r["source"] for r in order} and
        len(native)==len(order)==len({r["mapped"] for r in order})==174,"identity")
require(all(r["mapped"] in (r["source"],"M69_"+r["source"]) and
            abs(float(r["bounds_mm"])) < 1e-6 and abs(float(r["volume_mm3"])) < 1e-5
            for r in order),"reported mapping")
counts = []
for row in stages:
    group = [r for r in order if r["stage"] == row["index"]]
    require(len(group)==int(row["bodies"]) and
            all(r["action"]==row["group"] for r in group), "stage mismatch")
    counts.append(len(group))
require(counts == [2,32,4,72,16,16,8,24],"stages")
for tag in ("LF","RF","LB","RB"):
    require({r["source"] for r in order if r["side"]==tag and r["stage"]=="3"} ==
            {f"{tag}_{name}{i}" for i in range(6) for name in ("up","flat","wn")},tag)

angles = cq.importers.importStep(str(s/"mount/angles.step")).val().Solids()
require(len(angles)==4,"STEP angle count")
differences = []
for row in (r for r in order if r["stage"]=="2"):
    a = native[row["source"]]
    b, = [q for q in angles if math.dist(bounds(a),bounds(q))<1e-5]
    require(b.isValid() and row["mapped"]=="M69_"+row["source"],"angle ID")
    differences.append(cut(a,b)+cut(b,a))
    holes = {tuple(round(v,5) for v in p[:2]) for p,d in bores(b,3.4,2)}
    axes = set()
    for j in range(6):
        (p,_), = bores(native[f"{row['side']}_up{j}"],3,2)
        axes.add(tuple(round(v,5) for v in p[:2]))
    require(holes==axes and len(axes)==6,"angle alignment")
require(max(differences)<1e-5,"solid mismatch")

# Opposed rail drilling goes through separate walls. The rail is hollow.
projections, gaps, trimmed = [], [], []
for rail in ("R1","R-1"):
    def walls(axis):
        for face in native[rail].Faces():
            if face.geomType()=="CYLINDER":
                c=BRepAdaptor_Surface(face.wrapped).Cylinder()
                if abs(c.Radius()-5.1)<1e-6 and abs(c.Axis().Direction().Coord()[axis])>.999999:
                    yield face
    # Use bounding box exclusion to avoid expensive unrestricted extrema.
    aa, bb = list(walls(2)), list(walls(1))
    for a in aa:
        for b in bb:
            d = separation(bounds(a),bounds(b))
            if d <= 8.4:
                trimmed.append(a.distance(b))
    vertical = list(bores(native[rail],5.1,2))
    transverse = list(bores(native[rail],5.1,1))
    require((len(vertical),len(transverse))==(24,8),"trimmed rail holes")
    for p,a in vertical:
        for q,b in transverse:
            projections.append(abs(p[0]-q[0])-10.2)
            gaps.append(separation(a,b))
require(abs(min(projections)-.3)<1e-5 and min(gaps)>5.65,"bore separation")
# Cylindrical sleeve exteriors span the cavity. The closest axial projections
# must overlap within the actual finite lengths to attain their line gap.
sleeve_gaps = []
for tag in ("LF","RF","LB","RB"):
    for i in range(6):
        (p,a), = bores(native[f"{tag}_tube{i}"],5,2)
        for j in range(2):
            (q,b), = bores(native[f"{tag}_limiter{j}"],5,1)
            require(a[2]<q[2]<a[5] and b[1]<p[1]<b[4], "skew sleeve axes")
            sleeve_gaps.append(abs(p[0]-q[0])-10)
require(abs(min(sleeve_gaps)-.5)<1e-5,"sleeve clearance")
totals = [sum(int(row[k]) for row in stages) for k in
          ("early","blocked_early","late","blocked_late")]
require(totals==[140,0,24,16],"reported corridors")
require([(r["group"],int(r["blocked_late"])) for r in stages if int(r["late"])]
        ==[("module",4),("cap",4),("bolts",8)],"late categories")
print("174 mapped IDs, 4 STEP angles bilateral differences <1e-5 mm3 each, 24/24 tie axes aligned")
print(f"Projected drill gap {min(projections):.3f} mm, trimmed face separation >= {min(gaps):.3f} mm, sleeve gap {min(sleeve_gaps):.3f} mm")
require(0 < len(trimmed) <= 384 and min(gaps)<min(trimmed)<8.4,"wall distance")
print(f"Minimum distance between actual trimmed cylindrical faces {min(trimmed):.4f} mm. No material rating.")
print("Stage records only: 140 early clear, 16/24 late blocked (4 modules, 4 caps, 8 bolt paths)")
print("Separate local check sequence74: housings obstruct 24/24 lower bit and head paths each")
print("No full-body replay, demonstrated material strength or release.")
