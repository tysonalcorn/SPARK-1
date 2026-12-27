# SPDX-License-Identifier: MIT
"""Offline comparison, millimetres unless stated. Assertions required."""
import sys, csv, math, hashlib
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
if not __debug__: raise RuntimeError('Use Python with assertions enabled')
def rows(root,name):
    with (root/(name+'.csv')).open(encoding="utf-8") as f:
        data=list(csv.DictReader(f))
    assert data and all(r.get('release','0')=='0' for r in data)
    return data
def keyed(root,name,key='id'):
    a=rows(root,name)
    t={r[key]:r for r in a}
    assert len(t)==len(a)
    return t
def near(x,y,tol=1e-6):
    assert abs(float(x)-float(y))<tol,(x,y)
import cadquery as cq
G,H=map(Path,sys.argv[1:3])
import os
brep=Path(os.environ['R75_LOWER_BREP'])
assert hashlib.sha256(brep.read_bytes()).hexdigest()=='13379c043cd49d77d359cbf524b79c0bafc1cda33b48c45aa8143995ae6f2476'
occ=keyed(G,'out/occurrences','s_id')
box=keyed(G,'basis/s71_station')
model=dict(zip(occ,cq.Shape.importBrep(str(brep)).Solids(),strict=True))
assert len(model)==374
for k,s in model.items():
    q=s.BoundingBox()
    assert s.isValid() and s.Volume()>0
    near(s.Volume(),box[k]['mm3'],1e-5)
    for field,x in zip('xyzXYZ',[q.xmin,q.ymin,q.zmin,q.xmax,q.ymax,q.zmax]):
        near(x,box[k][field],.00001)
print('R75 original chassis BREP matches all 374 G78 keyed volumes and extents. No full assembly claim.')
early={k:b for k,b in model.items() if int(occ[k]['phase'])<3}
assert len(early)==176
assign=keyed(H,'out/assign')
order=keyed(H,'out/order','screw')
def volume(a,b):
    return sum(abs(i.Volume()) for i in a.intersect(b).Solids())
bounds={k:s.BoundingBox() for k,s in early.items()}
cases=0
for k,t in order.items():
    x,y=float(assign[k]['x']),float(assign[k]['y'])
    upward=t['head_side']=='below'
    z= float(box[k]['z']) if upward else float(box[k]['Z'])
    dz=-1 if upward else 1
    h=6 if upward else 8
    length=float(t['L_mm'])+h
    for d in ([10.22,10.72] if upward else [13.27 if k.startswith('hbolt') else 13.44,13.94]):
        gauge=cq.Solid.makeCylinder(d/2,length,(x,y,z-dz*h),(0,0,dz))
        q=gauge.BoundingBox()
        for key,s in early.items():
            b=bounds[key]
            if min(q.xmax-b.xmin,b.xmax-q.xmin,q.ymax-b.ymin,b.ymax-q.ymin,q.zmax-b.zmin,b.zmax-q.zmin)>1e-7:
                assert volume(s,gauge)<1e-6,(key,k)
            cases+=1
assert cases==5632
print('16 head paths × 2 gauges × 176 early shapes clear, tangent faces allowed. No access claim with table present.')
# Inspect the sleeve shank gap separately. A transverse slip of the shaft is a sensitivity only.
witness=[]
for k,t in order.items():
    a=assign[k]
    sleeve,=[name for name,row in assign.items()if row['x']==a['x'] and row['y']==a['y'] and row['shopping_line']=='S60']
    p,q=model[k],model[sleeve]
    # The bolt head may touch the sleeve end face. Restrict the radial test to a midspan 2 mm slice.
    zc=.5*(float(box[sleeve]['z'])+float(box[sleeve]['Z']))
    sl=cq.Solid.makeBox(20,20,2,(float(a['x'])-10,float(a['y'])-10,zc-1))
    p,q=p.intersect(sl),q.intersect(sl)
    assert p.Volume()>1 and q.Volume()>1
    near(p.distance(q),.35,1e-5)
    assert volume(p.translate((.34,0,0)),q)<1e-6
    assert volume(p.translate((.36,0,0)),q)>1e-5
    witness.append(k)
print(len(witness),'nominal shank to sleeve pairs. 0.35 mm radial gap, all clear at 0.34 mm, all hit at 0.36 mm X shift. No measured tolerance.')

