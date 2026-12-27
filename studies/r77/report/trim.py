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
from itertools import combinations
S=Path(sys.argv[1])
vol={r['item']:float(r['mm3'])for r in rows(S,'out/exchange') if r['type']=='step'}
parts={}
for n in ['cap','ring','centre']:
    obj=cq.importers.importStep(str(S/'exchange'/(n+'.step'))).val()
    assert obj.isValid() and len(obj.Solids())==1
    parts[n]=obj.Solids()[0]
    near(parts[n].Volume(),vol[n],2e-5)
v=math.pi*(58**2*3-4*(2.45**2*.75+1.75**2*.45+3.40**2*1.8))
near(v,vol['cap'],1e-5)
near(math.pi*(42**2-35**2)*2.5,vol['ring'],1e-5)
near(math.pi*32**2*3.5,vol['centre'],1e-5)
for k,j in combinations(parts,2):
    assert sum(abs(q.Volume())for q in parts[k].intersect(parts[j]).Solids())<1e-7
near(parts['ring'].distance(parts['centre']),3)
near(sum(x.Volume()for x in parts.values()),vol['single'],1e-5)
# Section through each local fastener centre. Check actual material thickness between the recesses.
for sx in (-1,1):
    for sy in (-1,1):
        x=sx*52/math.sqrt(2)
        y=sy*52/math.sqrt(2)
        def section(offset):
            probe=cq.Solid.makeCylinder(.02,5,(x+sx*offset,y,-1))
            return sum(q.Volume()for q in parts['cap'].intersect(probe).Solids())/(math.pi*.02**2)
        for radius,height in [(1.65,0),(2,.45),(2.6,1.2),(3.5,3)]:
            near(section(radius),height,1e-5)
passed=Counter()
a=rows(S,'out/coupon_stack')
for r in a:
    shrink,theta,t=float(r['pitch_fraction_loss']),math.radians(float(r['clock_deg'])),float(r['per_surface_mm'])
    axis=math.hypot(52-52*(1-shrink)*math.cos(theta),52*(1-shrink)*math.sin(theta))
    room=[.25-axis-2*t,.65-axis-2*t,.45-2*t,.20-2*t]
    for v,key in zip(room,['shank_room_mm','head_room_mm','web_mm','recess_mm']):near(v,r[key],5.1e-6)
    ok=min(room)>1e-6
    assert ok==bool(int(r['positive_all_four']))
    passed[t]+=int(ok)
assert passed[0.]==12 and passed[.05]==8
assert len(a)==60 and sum(passed.values())==20 and not any(v for t,v in passed.items() if t>=.10)
print('Three valid standalone STEP solids, %.6f mm³ total. No interpenetration, ring to centre radial gap 3 mm.'%sum(x.Volume()for x in parts.values()))
print('Four recesses verified at four radii each. Nominal 0.45 mm web, 0.20 mm head recess. 20/60 positive, none at or above 0.10 mm per surface.')
print('Detached shape only. Face contact does not establish adhesion, fastening, wheel clearance or load capacity.')
