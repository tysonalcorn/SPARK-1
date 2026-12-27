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
L=Path(sys.argv[1])
local=Path(__file__).with_name('contact54.brep')
screw,rail=cq.Shape.importBrep(str(local)).Solids()
assert all(s.isValid() for s in (screw,rail))
catalog=keyed(L,'census54')
for k,s in [('H12_M3_7_1',screw),('rail51_-1',rail)]:
    near(s.Volume(),catalog[k]['solid_mm3'],1e-5)
b=screw.BoundingBox()
head=((b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,b.zmin)
for f,x in zip('xyz',head):near(keyed(L,'axesupper54')['H12_M3_7_1'][f],x)
def common(a):
    return sum(abs(x.Volume()) for x in rail.intersect(a).Solids())
for r in rows(L,'rail54'):
    s=screw.translate((0,0,-float(r['distance'])))
    near(common(s),r['overlap'],2e-6)
    near(s.distance(rail),r['gap'],2e-6)
assert common(screw.translate((0,0,-1.399)))<1e-7
assert common(screw.translate((0,0,-1.401)))>.01
print('34 recorded poses reproduced. Seat clearance %.3f mm. First contact bracket [1.399,1.401]. Volume at 1.50 = %.6f mm³.'%(screw.distance(rail),common(screw.translate((0,0,-1.5)))))
assert common(screw.translate((0,0,-23)))==0
print('A clear endpoint at 23 mm is unreachable by a straight sweep.')
results=[]
for p in rows(L,'approach_angle54'):
    t=math.radians(float(p['angle_to_Y']))
    v=(0,math.sin(t),-math.cos(t))
    tip=tuple(x+.05*y for x,y in zip(head,v))
    tool=cq.Solid.makeCylinder(float(p['R']),35,tip,v)
    actual=common(tool)
    near(actual,p['mm3'],.0001)
    results.append(actual)
assert len(results)==49 and min(results)>0
print('All 49 straight cylinders hit the rail. Minimum common volume %.4f mm³. No access or removal approval.'%min(results))

