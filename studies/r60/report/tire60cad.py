# SPDX-License-Identifier: MIT
"""Optional local replay with CadQuery and original geometry. Distances in mm, volumes in mm^3."""
from tire60 import B,D,rows,fault,scenes
import math, cadquery as cq

A = dict(zip(B,cq.Shape.importBrep(str(D/'station.brep')).Solids(),strict=True))
for key,t in A.items():
    bb = t.BoundingBox()
    assert max(abs(a-b) for a,b in zip((bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax),B[key]))<1e-4
def seats(V):
    checks = []
    for name,u in V.items():
        if name[:2] not in ('LF','LB','RF','RB') or name[2:5]!='_st' or not name.endswith('bolt'):
            continue
        seat = V[name[:2]+'_face']
        n = -1 if name[0]=='L' else 1
        corrected = u.translate((0,n*.25,0))
        checks.append((round(u.distance(seat),7),round(corrected.distance(seat),7),round(corrected.intersect(seat).Volume(),7)))
    print('standoff seats checked, unique gap/as-shifted gap/overlap',len(checks),sorted(set(checks)))
seats(A)
H = 12.7
upper = cq.Solid.makeBox(600,1000,100+H,(0,-500,-100))
def state(s):
    return round(s.distance(upper),6),round(s.intersect(upper).Volume(),6)
for k in ['LF_tread','B53_arm']:
    print(k,'40.50 from lip, gap/overlap',state(A[k].translate((-216.5,0,0))))
v = A['B53_arm']
for x in [46.5,143]:
    print('source',x,'sink 1.5',state(v.rotate((0,0,0),(0,1,0),-math.degrees(H/374)).translate((x,0,198*H/374-1.5))))
for sink in [0,1.5,1.6]:
    print('axle 143 sink',sink,state(v.rotate((-198,0,75),(-198,1,75),-math.degrees(math.asin(H/374))).translate((143,0,-sink))))
for j,u in enumerate(cq.Shape.importBrep(str(D/'root_relief.brep')).Solids()):
    v = u.rotate((-198,0,75),(-198,1,75),-math.degrees(math.asin(H/374))).translate((143,0,-1.6))
    print('BE relief',j,'at axle 143 sink 1.6 gap/overlap',state(v))
v = A['Rwall'].rotate((-198,0,75),(-198,1,75),-math.degrees(math.asin(H/374)))
for sink in [0,1.6]:
    print('Rwall both variants 156.25 sink',sink,'gap/overlap',state(v.translate((156.25,0,-sink))))
lower = cq.Solid.makeBox(1000,1000,100,(-500,-500,-100))
for scene in scenes:
    clear,(a,b,c),*_ = fault(next(t for t in rows('mass') if t['scenario']==scene),1.5)
    n = math.hypot(b,c)
    v = A['RB_face'].rotate((0,0,0),(c,-b,0),math.degrees(math.atan(n))).translate((0,0,a/math.hypot(1,n)))
    print(scene,'RB face volume inside floor',round(v.intersect(lower).Volume(),6))

# Optional checks with the original unmodified assembly. No extraction or network access.
import sys
if '--full' in sys.argv[2:]:
    import zipfile, io
    with zipfile.ZipFile(D/'G57B.zip') as src:
        ids = src.read('order.txt').decode().splitlines()
        body = cq.Shape.importBrep(io.BytesIO(src.read('assembly.brep')))
    V = dict(zip(ids,body.Solids(),strict=True))
    seats(V)
    door = V['W9_L_tail_door']
    for size in [0,2.5,3.1]:
        tire = cq.Solid.makeCylinder(75+size,44+2*size,(-198,214-size,75),(0,1,0))
        tire = tire.rotate((-45,0,47),(-45,1,47),-1.2)
        print('LB to W9_L_tail_door at -1.2 deg, growth/gap/volume',size,
              round(tire.distance(door),7),round(tire.intersect(door).Volume(),7))

