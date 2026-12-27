# SPDX-License-Identifier: MIT
"""Join two local stationary STEP views only. Coordinates in mm. No host access."""
import csv,sys,itertools,math
from pathlib import Path
import cadquery as cq

s,e=map(Path,sys.argv[1:])
def parts(folder,model,records):
    bodies=cq.importers.importStep(str(folder/model)).solids().vals()
    rows=list(csv.DictReader((folder/records).open()))
    rows=[r for r in rows if r.get('format',model)==model]
    assert len(bodies)==len(rows)
    for r,b in zip(rows,bodies):
        assert b.isValid() and b.Volume()>0 and r['release']=='0'
        assert math.isclose(b.Volume(),float(r.get('volume',r.get('read_mm3'))),rel_tol=.00002,abs_tol=.0001),r['id']
    return {r['id']:b for r,b in zip(rows,bodies)}
def door():
    records=[r for r in csv.DictReader((s/'out/native.csv').open()) if r['format']=='D71.step']
    bodies=cq.importers.importStep(str(s/'exchange/D71.step')).solids().vals()
    assert len(records)==len(bodies)==17
    return {r['id']:b for r,b in zip(records,bodies)}
d=door()
a=parts(e,'loom76.step','tables/loom76.csv')
b=parts(e,'pull76.step','tables/pull76.csv')
assert (len(a),len(b))==(42,7)
def overlaps(a,b):
    pairs=0; close=0; out={}
    for (n,x),(m,y) in itertools.product(a.items(),b.items()):
        pairs+=1
        A=x.BoundingBox();B=y.BoundingBox()
        if any(getattr(A,k+'max') < getattr(B,k+'min') or getattr(A,k+'min')>getattr(B,k+'max') for k in 'xyz'):continue
        close+=1
        v=x.intersect(y).Volume()
        if v>1e-5:out[n,m]=v
    return pairs,close,out
n,k,o=overlaps(a,d)
assert not o,o
print(f'42 loom by 17 D71 shapes. {n} local pairs, {k} bounding candidates, no positive overlap.')
n,k,o=overlaps(b,d)
assert len(o)==3 and all(m=='D71_hatch' for _,m in o)
assert abs(sum(o.values())-243)<1e-5
print(f'Tool gauges by D71. {n} local pairs, closed hatch blocks three handles by {sum(o.values()):.3f} mm3 total.')
for name in ['J_entry','U_entry','J_upper']:
    tube=a[name]
    clips={name[0]+'_'+('grip' if name=='J_upper' else 'seat')+str(i):0 for i in (0,1)}
    clips={k:a[k] for k in clips}
    clearance=min(tube.distance(j) for j in clips.values())
    assert abs(clearance-.1)<1e-5
    residual=overlaps({name:tube.translate((0,.11,0))},clips)[-1]
    assert len(residual)==1
    print(f'{name} centered radial clearance {clearance:.3f}, positive overlap at +0.11 Y {sum(residual.values()):.5f} mm3.')
print('Centered guides have no positive cable clamping contact in this rigid model. No pull rating, retention, full-host fit or energized use.')

