"""Inspect the parked geometry. This script does not move or control any hardware."""
from itertools import product
from math import sin, cos, radians, degrees, asin, hypot, pi
from pathlib import Path
import csv
import hashlib
import io
import zipfile

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

D = Path(__file__).resolve().parent
SRC = D.parents[1] / "l8" / "native" / "C7B.zip"
cq.Shape._bool_op.__defaults__ = (False,)


def dump(path, rows):
    with (D / path).open("w", newline="") as s:
        w = csv.DictWriter(s, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def bb(q):
    b = q.BoundingBox()
    return tuple(round(getattr(b, k+t), 5) for t in ("min", "max") for k in "xyz")


def vol(s):
    return sum(abs(t.Volume()) for t in s.Solids())


def inspect():
    assert hashlib.sha256(SRC.read_bytes()).hexdigest() == (
        "54aa30e19a6a482e8130e9a4d947024d43d628b8a648c4d77877c128c44a7867")
    with zipfile.ZipFile(SRC) as z:
        h = dict(zip(z.read("installed.txt").decode().splitlines(),
                     cq.Shape.importBrep(io.BytesIO(z.read("installed.brep"))).Solids(), strict=True))
    assert len(h) == 801
    rows = []

    # Assert actual turned surfaces, including useful depth and counterface diameters.
    def cyl(name, axis, size, lo, hi):
        ix = "xyz".index(axis)
        tr = [i for i in range(3) if i != ix]
        faces = [bb(f) for f in h[name].Faces() if f.geomType() == "CYLINDER"]
        hit = [b for b in faces if abs(b[ix]-lo) < .001 and abs(b[ix+3]-hi) < .001
               and all(abs(b[i+3]-b[i]-size) < .001 for i in tr)]
        assert hit, (name, size, lo, hi, faces)
        rows.append(dict(id=name, axis=axis, diameter_mm=size, low=lo, high=hi, count=len(hit)))
    for x, y in product((-1, 1), repeat=2):
        key = f"_{x}_{y}"
        lo, hi = "B2_lower"+key, "B2_upper"+key
        b = bb(h[lo])
        assert b == (76*x-6,111*y-6,883,76*x+6,111*y+6,940)
        assert bb(h[hi]) == (*b[:2],920,*b[3:5],980.7)
        cyl(lo, "z", 5, 883, 894)
        cyl(hi, "z", 4, 974.5, 980.7)
        cyl("B2_crown"+key, "z", 4, 974.7, 982.7)
        cyl("B2_anchor"+key, "z", 5, 877.9, 893.4)
        cyl(lo, "x", 4, *sorted((70*x,76*x)))
        cyl(hi, "x", 4.4, *sorted((76*x,82*x)))
        for z in (924,936):
            cyl("B2_splice"+key+"_"+str(z), "x", 4, *sorted((70*x,82*x)))
    for j, z in enumerate((875, 898)):
        for dia in (40, 52):
            cyl("L_6808_"+str(j), "z", dia, z, z+7)
    for j, z in enumerate((887,893)):
        for dia in (6,19):
            cyl("DV_626_"+str(j), "z", dia, z, z+6)
    for y in (-1,1):
        for dia in (10,19):
            cyl("L_6800_"+str(y), "y", dia, *sorted((63*y,68*y)))
        for tag, a, b in (("60",60,63),("68",68,70.5)):
            cyl(f"B2_shim_{tag}_{y}", "y", 12.8, *sorted((a*y,b*y)))
    for name, axis, dia, a, b in (
            ("DV_pinion_link","z",8.8,885.25,887), ("DV_inner_spacer","z",8.7,899,901.8),
            ("L_cup","z",49,882,898), ("L_spindle","z",40,869.5,905),
            ("B2_locknut","z",45,870,875), ("B2_lock_-1","y",5.5,-70.5,-58.5),
            ("L_fork_-1","y",5.8,-70,-62), ("B2_stop_-1","y",4,-70.18,-49),
            ("L_fork_-1","y",4.06,-70,-62), ("B2_keeper_-1","y",15.6,-69.95,-68)):
        cyl(name, axis, dia, a, b)
    # Spindle abutment is annular but interrupted by six holes.
    at_top = [f for f in h["L_spindle"].Faces() if f.geomType() == "CYLINDER"
              and bb(f)[2:3] == (905,) and bb(f)[5] == 907.3]
    assert len(at_top) == 6 and all(abs(BRepAdaptor_Surface(f.wrapped).Cylinder().Radius()-22) < .001 for f in at_top)
    rows.append(dict(id="L_spindle interrupted",axis="z",diameter_mm=44,low=905,high=907.3,count=6))
    dump("seats.csv", rows)

    # Independent point-distance witness, robust if a direct common-volume call is empty.
    lower, upper = h["B2_lower_1_1"], h["B2_upper_1_1"]
    witness = (75,115,936)
    point = cq.Vertex.makeVertex(*witness)
    sphere = cq.Solid.makeSphere(.1, witness, angleDegrees1=-90, angleDegrees2=90)
    assert abs(sphere.Volume()-4*pi*.1**3/3) < 1e-10
    data = []
    for angle in (0,.01,.04,.1,.5,1):
        other = upper.rotate((0,0,0),(0,0,1),angle)
        inc = [q.isInside(witness,1e-7) for q in (lower, other)]
        dist = [min(point.distance(f) for f in q.Faces()) for q in (lower, other)]
        raw = vol(lower.intersect(other))
        in_both = all(inc) and min(dist) > .1
        proved = sphere.Volume() if in_both else 0
        if angle == 1:
            assert in_both
            for q in (lower, other):
                assert abs(vol(sphere.intersect(q))-sphere.Volume()) < 1e-8
        if angle == .01:
            assert raw > 4
        data.append(dict(yaw_deg=angle, raw_common_mm3=round(raw,8), in_lower=int(inc[0]),
                         in_upper=int(inc[1]), lower_distance_mm=round(dist[0],7),
                         upper_distance_mm=round(dist[1],7), sphere_bound_mm3=round(proved,9),
                         verdict="interference" if max(raw, proved) > 1e-6 else "touch"))
    dump("yaw.csv", data)
    print("witness", data[-1])

    # In the rotating lug frame compute the clear radius at the fixed stop center.
    # Midplane is 5 mm from either side of the lug and the slot passes through it.
    lug = h["L_lug_-1"]
    def gap(a):
        p = cq.Vertex.makeVertex(37+16*sin(radians(a)), -55, 954-16*cos(radians(a)))
        return p.distance(lug)-2
    assert abs(gap(0)-.30) < .001
    rotation = []
    for sign in (-1,1):
        a,b = 0.,15.
        assert gap(sign*b)<0
        for _ in range(27):
            m = (a+b)*.5
            if gap(sign*m) > 0:
                a=m
            else:
                b=m
        rotation.append(dict(path="slot only", angle_deg=round(sign*a,6), lever_mm=16,
                             travel_mm=round(16*radians(a),6)))
    r = hypot(13,8)
    rotation.append(dict(path="park shoulder only", angle_deg=round(degrees(2*asin(.15/(2*r))),6),
                         lever_mm=round(r,6), travel_mm=.15))
    dump("pitch.csv", rotation)
    print("isolated limits",rotation)
    # Four entrance gauges for independent bench supports. These are not installed geometry.
    # Set the nose 0.10 below the crown and verify a solid surface directly above its footprint.
    with zipfile.ZipFile(D.parent / "cad" / "N9.zip") as z:
        additions = dict(zip(z.read("parts.txt").decode().splitlines(),
                             cq.Shape.importBrep(io.BytesIO(z.read("parts.brep"))).Solids(), strict=True))
    with (D.parent / "cad" / "register.csv").open() as f:
        retired = {r["replaces"] for r in csv.DictReader(f) if r["replaces"]}
    installed = {k:q for k,q in h.items() if k not in retired} | additions
    limits = {k:bb(q) for k,q in installed.items()}
    with (D.parents[1]/"l8"/"review"/"positions.csv").open() as f:
        for r in csv.DictReader(f):
            if r["source"] == "S30" and r["id"] not in retired:
                limits[r["id"]] = tuple(map(float,r["bounds_mm"].split()))
    def meets(a,b):
        return all(min(a[i+3], b[i+3]) - max(a[i], b[i]) > 1e-5 for i in range(3))
    access=[]
    for i,j in product((-1,1), repeat=2):
        x,y = 136*i,38*j
        p = cq.Solid.makeBox(10,10,.05,(x-5,y-5,980.7))
        land = vol(p.intersect(h["L_crown_plate"]))/.05
        sweep = cq.Solid.makeBox(82,16,16,(min(128*i,210*i),y-8,962.6))
        tip = cq.Solid.makeBox(79,10,2,(min(131*i,210*i),y-5,978.6))
        tool = sweep.fuse(tip).clean()
        b = bb(tool)
        for k,lim in limits.items():
            if not meets(b,lim):
                continue
            assert k in installed, k
            v = vol(tool.intersect(installed[k]))
            access.append(dict(x=x,y=y,crown_land_mm2=round(land,5), obstructor=k, overlap_mm3=round(v,5)))
    dump("catch-access.csv",access)
    print("catch access",access)

    # Alternative paired probes enter through each door station along +/-Y, then rise 18.6.
    # The swept solids describe an access envelope, not an installed fixture.
    entrance=[]
    for i,j in product((-1,1), repeat=2):
        x,y = 65*i,119.5*j
        def rod(w, y0, y1, z0, z1):
            return cq.Solid.makeBox(2*w,y1-y0,z1-z0,(x-w,min(j*y0,j*y1),z0))
        surface = rod(2.5,117,122,980.7,980.75)
        land = vol(surface.intersect(h["L_crown_plate"]))/.05
        for mode,tool in [("arm16",rod(4,115,194,930,964.6)),("arm24",rod(4,115,194,922,964.6)),("in",rod(2.5,117,194,946,962)),
                          ("rise",rod(2.5,117,122,946,980.6))]:
            b = bb(tool)
            clash = []
            for k,lim in limits.items():
                if not meets(b,lim):
                    continue
                assert k in installed, k
                v=vol(tool.intersect(installed[k]))
                if v>1e-5:
                    clash.append((k,round(v,6)))
            entrance.append(dict(x=x,y=y,crown_land_mm2=round(land,4),mode=mode,
                                 obstructions="|".join(k for k,v in clash) or "-",
                                 mm3=round(sum(v for k,v in clash),6)))
    assert all(abs(r["crown_land_mm2"]-25)<1e-5 and (r["obstructions"]=="-" if r["mode"]=="rise" else r["obstructions"].startswith("N9_door_")) for r in entrance)
    dump("door-path.csv",entrance)
    for r in entrance:
        print("door",r)




if __name__ == "__main__":
    inspect()
