"""S41 horizontal fixture, independent digital screen. Python 3, CadQuery 2.7.
Run python3 -B bed/audit.py [S41-review-archive] from the review root.
"""
from csv import DictReader
from hashlib import sha256
from io import BytesIO, StringIO
from math import atan, cos, degrees, sin
from pathlib import Path
from sys import argv
from zipfile import ZipFile

import cadquery as cq
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape

data = Path(argv[1] if len(argv)>1 else "inputs/SPARK-1-S41-review.zip").read_bytes()
digest = sha256(data).hexdigest()
assert digest == "39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91"
z = ZipFile(BytesIO(data))
def rows(rel):
    return list(DictReader(StringIO(z.read("studies/"+rel).decode())))

table = rows("s41/results/bed.csv")
raw = ZipFile(BytesIO(z.read("studies/s41/results/bed.zip"))).read("assembly.brep")
shape = TopoDS_Shape()
BRepTools.Read_s(shape, BytesIO(raw), BRep_Builder())
parts = dict(zip([r["id"] for r in table], cq.Shape.cast(shape).Solids(), strict=True))
ladder = {r["id"]: parts[r["id"]] for r in table if r["group"]=="ladder"}
fixed = {k:v for k,v in parts.items() if k not in ladder}
assert (len(ladder), len(fixed)) == (35, 94)
for r in table:
    v = parts[r["id"]]
    assert abs(v.Volume()-float(r["mm3"])) < .001
    assert max(abs(a-float(r[t])) for a,t in zip(v.Center().toTuple(), ("cx","cy","cz"))) < .001
rho = {r["id"]:float(r["density_g_cm3"]) for r in rows("s39/results/parts.csv") if r["id"] in ladder}
mass = {k:v.Volume()*rho[k]*1e-6 for k,v in ladder.items()}
m = sum(mass.values())
cx,cy,cz = (sum(mass[k]*v.Center().toTuple()[i] for k,v in ladder.items())/m for i in range(3))
W = m*9.80665
print("S41 bed, digital HOLD",digest)
print(f"129 BREP solids. 35 ladder bodies {m:.6f} kg, CG {cx:.4f} {cy:.4f} {cz:.4f} mm. X up.")
for lo,hi in ((285,790),(261,812)):
    r = W*(hi-cz)/(hi-lo)
    print(f"Static rigid centerline contacts Z{lo}/{hi}: {r:.5f}/{W-r:.5f} N, total over both posts.")
print(f"Both primaries lost: 2 mm level fall {2*W:.4f} mJ. 0.1 mm linear stop peak {42*W:.3f} N total.")

# One full rail absent. First rigid contact at the far edge of the catch bar.
# With fixed pivot, horizontal distance to this edge gives tan(angle), not sin(angle).
for lost,pivot,edge in ((285,780.475,251.475),(790,294.525,821.525)):
    arm = pivot-edge
    def drop(t):
        a = atan(t/arm)
        return (cx+72)*(1-cos(a))+(pivot-cz)*sin(a)
    d, df = drop(2), drop(2.1)
    # Static contact reactions at first touch. No lever-arm sharing assumption across Y.
    a = atan(2/arm)
    r = W*((pivot-cz)*cos(a)+(cx+72)*sin(a))/arm
    print(f"Lost Z{lost}: {abs(degrees(a)):.5f} deg, CG down {d:.5f} mm, {W*d:.4f} mJ."
          f" Static catch/pivot {r:.4f}/{W-r:.4f} N. 0.1 mm linear catch peak {2*W*df/.1:.2f} N.")
print("Ideal energy comparisons assume no rebound or pivot slip. No member or impact capacity inferred.")

def overlaps(a,b):
    return all(min(getattr(a,t+"max"),getattr(b,t+"max"))-max(getattr(a,t+"min"),getattr(b,t+"min"))>1e-5 for t in "xyz")
bounds = {k:v.BoundingBox() for k,v in fixed.items()}
def hits(dy,dz,yaw,loss=None):
    out=[]
    for k,v in ladder.items():
        part = v.rotate((0,0,536.5),(1,0,536.5),yaw).translate((0,dy,dz))
        if loss:
            station,pivot,edge,gap=loss
            angle=degrees(atan(gap/(pivot-edge)))
            part=part.rotate((-72,0,pivot),(-72,1,pivot),angle)
        b = part.BoundingBox()
        for key,target in fixed.items():
            if loss and f"_P{station}" in key:
                continue
            if overlaps(b,bounds[key]):
                volume = sum(q.Volume() for q in part.intersect(target).Solids())
                if volume>1e-5:
                    out.append((k,key,round(volume,5)))
    if loss: return out
    print(f"Whole ladder +X yaw about Y0 Z536.5 {yaw} deg, then Y{dy} Z{dz} mm: {len(out)} hits",out)
    return out
for lost,pivot,edge,catch in ((285,780.475,251.475,"bed_S261"),(790,294.525,821.525,"bed_S812")):
    assert not hits(0,0,0,(lost,pivot,edge,1.99))
    out=hits(0,0,0,(lost,pivot,edge,2.01))
    assert {k for k,v,_ in out if v==catch} == {"post-1_-1","post-1_1"} and len(out)==2
    print(f"Lost Z{lost} BREP. 1.99 mm edge drop clear, 2.01 mm both posts intersect {catch}.")
assert not hits(1.3,1.6,0)
assert not hits(0,0,.2)
clashes = hits(1.3,1.6,.2)
assert len({k for k,_,_ in clashes if k.startswith("post")})==2

# Loose central rib translated downward in X. Ends just touch post side planes.
rib = "rib_-1_415"
v = ladder[rib].BoundingBox()
sweep = cq.Solid.makeBox(v.xlen+80,v.ylen,v.zlen,(v.xmin-80,v.ymin,v.zmin)).BoundingBox()
assert not any(overlaps(sweep,b) for b in bounds.values())
print(f"Detached middle rib {mass[rib]:.5f} kg, 80 mm -X sweep clears all fixture envelopes."
      f" Potential change {80*mass[rib]*9.80665:.2f} mJ. Excludes adjoining clamps and substrate.")
for tag,bolt in [("bed_P285","bolt_P285"),("bed_S261","bolt_S261"),("end_A",None)]:
    bottom = bounds[tag].xmin
    extra = f", bolt projects {bottom-bounds[bolt+'_125_1'].xmin:.3f} mm below" if bolt else ""
    print(f"{tag} underside X{bottom:.3f} mm"+extra)
# Sensitivity only. A point seat cannot provide a couple if the opposite foundation disappears.
kg = sum(fixed[r['id']].Volume()*1e-6*(2.7 if r['group'] in ('bed','cap','shoe') else 7.85)
         for r in table if "_P285" in r['id'])
reaction = W*(790-cz)/(790-285)+kg*9.80665
print(f"P285 including {kg:.4f} kg fixture mass. Symmetric Y±170 point seats {reaction/2:.3f} N each."
      f" Loss of one foundation leaves {reaction*.17:.3f} N m about the other if the load stays centered.")
print("No single flat bearing plane. Require stepped open foundations, lower tool access, independent loose-part catch and controlled guidance.")

