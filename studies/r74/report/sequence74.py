# SPDX-License-Identifier: MIT
"""Independent local G73 assembly and containment witnesses, dimensions in mm."""
import csv
import hashlib
from pathlib import Path
import sys
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common


def require(ok, label):
    if not ok:
        raise ValueError(label)


def bounds(s):
    b = s.BoundingBox()
    return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)


def volume(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    require(op.IsDone(), "CAD intersection failed")
    return sum(v.Volume() for v in cq.Shape.cast(op.Shape()).Solids())


base = Path(sys.argv[1]) / "basis"
for file, digest in [
    ("station.brep", "f90a111496678540e8237939549b322a3fe39c9adb0f6535bb22189ea5f4ca66"),
    ("station.csv", "7cbd82caceadb21ba2513bdc792ec4742eeb0067fef7079569b5dd51c3bef324"),
]:
    require(hashlib.sha256((base / file).read_bytes()).hexdigest() == digest, file)
solids = cq.Shape.importBrep(str(base / "station.brep")).Solids()
with (base / "station.csv").open(encoding="utf-8", newline="") as source:
    records = list(csv.DictReader(source))
part, box = {}, {}
for record, body in zip(records, solids, strict=True):
    key = record["id"]
    part[key], box[key] = body, bounds(body)
    errors = [u-v for u, v in zip(box[key], map(float, record["extents"].split()), strict=True)]
    require(body.isValid() and max(map(abs, errors)) < 1e-5, key)
    require(abs(body.Volume() - float(record["mm3"])) < 1e-4, key)
require(len(part) == len(solids) == 174, "station inventory")


def hits(test, keys):
    b = bounds(test)
    blocked = set()
    for key in keys:
        a = box[key]
        # Ignore boundary touches. Positive-volume interference only.
        if all(min(a[j+3], b[j+3]) - max(a[j], b[j]) > 1e-6 for j in range(3)):
            if volume(test, part[key]) > 1e-5:
                blocked.add(key)
    return blocked


# Reconstruct cumulative stages from the installed parts in the native model.
ties = {k for k in part if "_" not in k or k[3:].startswith(
    ("joined", "tube", "up", "flat", "wn", "limiter")) and "flatplate" not in k}
face = ties | {k for k in part if k[3:].startswith(("wheel", "housing", "pin", "flange"))}
require((len(ties), len(face)) == (110, 142), "stage counts")
poses = drivers = escape = 0
for prefix in ("LF_", "RF_", "LB_", "RB_"):
    lateral = 1 if prefix[0] == "L" else -1
    housing, wheel, shield = [prefix + k for k in ("housing", "wheel", "shield")]

    for i in range(6):
        key = prefix + "up" + str(i)
        x0,y0,z0,x1,y1,_ = box[key]
        start = ((x0+x1)/2, (y0+y1)/2, z0-80)
        # Straight lower bit and the additional swept head space when withdrawing.
        for radius in (4, (x1-x0)/2):
            probe = cq.Solid.makeCylinder(radius, 80, start)
            require(not hits(probe, ties - {key}), "early corridor " + key)
            require(hits(probe, face - {key}) == {housing}, "mounted corridor " + key)
        drivers += 1

    for d in (0, .25, 1, 2, 4.5, 5, 10, 35, 100, 200):
        for item in ("wheel", "housing", "pin0", "pin1"):
            moved = part[prefix + item].translate((0, lateral*d, 0))
            require(not hits(moved, ties), "bare module staging")
            poses += 1
    for i in range(2):
        pin = part[prefix+"pin"+str(i)]
        angle = part[prefix+"joined"]
        require(abs(pin.distance(angle)-.0275) < 1e-5, "pin pocket margin")
        require(volume(pin.translate((0,0,.028)), angle) > 1e-5, "pin offset")
        cap = part[shield].translate((0,lateral*.1,0))
        require(volume(cap, part[prefix+"tie"+str(i)]) > 1e-5, "transverse head")

    tire = part[wheel]
    require(abs(tire.distance(part[shield])-2.7) < 1e-5, "shield clearance")
    require(volume(tire.translate((0,lateral*2.71,0)),part[shield]) > 1, "axial catch")

    # Counterexample assumes a completely detached wheel free of the axle.
    # Bound it by the full tire cylinder. The two end disks and their center
    # rectangle cover every intermediate disk during longitudinal translation.
    # The final cylinder then bounds the full 200 mm lateral translation.
    a,b,c,d,e,f = box[wheel]
    x, z, r = (a+d)/2, (c+f)/2, (f-c)/2
    out = (0,lateral,0)
    y = b if lateral == 1 else e
    end = x + (40 if prefix[1] == "F" else -40)
    require(abs(r-75) < 1e-5 and abs(e-b-35) < 1e-5, "wheel size")
    first = cq.Solid.makeCylinder(r,e-b,(x,y,z),out)
    require(abs(volume(first,tire)-tire.Volume()) < .001, "cylinder bound")
    bridge = cq.Solid.makeBox(abs(end-x),e-b,2*r,(min(x,end),b,c))
    last = cq.Solid.makeCylinder(r,e-b+200,(end,y,z),out)
    for swept in (first, bridge, last):
        require(not hits(swept, part.keys()-{wheel}), "detached wheel sweep")
    require(abs(last.distance(part[shield])-1) < 1e-5, "lip bypass clearance")
    escape += 1

print("G73 local solids 110 ties / 142 face / 174 complete, all valid")
print(f"Lower bit and head paths each clear {drivers} early, blocked {drivers} by housings later")
print(f"Bare module part poses clear {poses}/160, +0.028 mm vertical pin offset binds 8/8")
print("Both ties block 0.10 mm shield lift outward at each corner. Tire hits at 2.71 mm.")
print(f"Detached cylinder bypass {escape}/4: 40 mm toward nearest end, 200 mm outward, 1 mm lip gap")
print("Local geometry only. Full enclosure, axle failure dynamics, supports and threads unverified.")
