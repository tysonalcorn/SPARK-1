# SPDX-License-Identifier: MIT
"""Compare S70 D70 to L52 lower bay. Rigid local gauge study only."""
import csv
from math import dist
from pathlib import Path
import sys

import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut


def check(test, label):
    if not test:
        raise ValueError(label)


def volume(a, b, operation=BRepAlgoAPI_Common):
    op = operation(a.wrapped,b.wrapped)
    check(op.IsDone(), "Boolean failed")
    return sum(q.Volume() for q in cq.Shape.cast(op.Shape()).Solids())


def box(body):
    b = body.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax


s, l = map(Path,sys.argv[1:])
old = cq.importers.importStep(str(s/"exchange/D70.step")).val().Solids()
new = cq.importers.importStep(str(l/"low52.step")).val().Solids()
check((len(old),len(new))==(24,42) and all(q.isValid() for q in old+new),"STEP")
with (l/"low52.csv").open(encoding="utf-8",newline="") as f:
    parts = {}
    for record, body in zip(csv.DictReader(f),new,strict=True):
        check(abs(body.Volume()-float(record["mm3"]))<1e-5 and record["release"]=="0","inventory")
        check(max(abs(a-b) for a,b in zip(box(body),map(float,record["bbox"].split())))<.0051,"box")
        parts[record["part"]] = body
check(len(parts)==42,"part IDs")
same = set()
reference = list(map(box,old))
for name,body in parts.items():
    bounds = box(body)
    candidates = [i for i,b in enumerate(reference) if dist(b,bounds) < 1e-5]
    check(len(candidates)==int(name.startswith("D70_")),name)
    for i in candidates:
        delta = volume(old[i],body,BRepAlgoAPI_Cut) + volume(body,old[i],BRepAlgoAPI_Cut)
        check(i not in same and delta<1e-5,name)
        same.add(i)
check(len(same)==16,"retained")
print("24 to 42 valid STEP solids, 16 retained by bilateral cuts, 8 gauges replaced by 26")

for tag, radial, overlap, draw in (("J",.33,13.277952,6.12),("U",.35,2.88,12.0)):
    plug = parts[tag+"_head_plug"]
    socket = parts[tag+"_body_mate"]
    grip = parts[tag+"_head_grip"]

    def clearance(item):
        return min(item.distance(parts[key]) for key in ("D70_comb","D70_spacer"))

    check(abs(clearance(grip)-radial)<1e-5,"grip")
    check(abs(box(socket)[5]-box(plug)[2]-draw)<1e-5,"mating depth")
    for d in (0,1,5,draw,15,20):
        check(volume(plug,socket.translate((0,0,-d)))<1e-5,"centered draw")
    for dx in (-.25,.25):
        g = clearance(grip.translate((dx,0,0)))
        shifted = plug.translate((dx,0,0))
        v = volume(shifted,socket)
        check(abs(g-(radial-.25))<1e-5 and abs(v-overlap)<1e-5,"lateral offset")
        for d in (draw-.1,draw+.1):
            check((volume(shifted,socket.translate((0,0,-d)))>1e-5)==(d<draw),"draw threshold")
    print(f"{tag} centered draw 6/6 clear. +/-0.25 mm X: grip gap {g:.3f} mm, "
          f"plug clash {v:.4f} mm3 until {draw:.2f} mm separation")
    # Hypothetical rotation of head-side gauges about the midpoint of the two seats.
    for angle in (.20,.25,.50):
        rot = ((0,106,0),(0,106,1),angle)
        gap = clearance(grip.rotate(*rot))
        hit = volume(plug.rotate(*rot),socket)
        check(gap>.08 and (hit>1e-5)==(angle>=(.25 if tag=="J" else .5)),"yaw")
        if angle==.50:
            print(f"{tag} +0.50 deg yaw: grip gap {gap:.4f} mm, plug clash {hit:.5f} mm3")
print("Registration witnesses only. Tool error, connector compliance, retention and cable travel are separate.")
