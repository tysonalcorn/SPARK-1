# SPDX-License-Identifier: MIT
"""Offboard enclosure proxy. Static tools, independent alignment and closed-case access."""
import csv, itertools, math, sys
from pathlib import Path
import cadquery as cq

root=Path(sys.argv[1])
def read(k):
    return list(csv.DictReader((root/'tables'/(k+'.csv')).open()))
def solids(k):
    a=read(k)
    b=cq.importers.importStep(str(root/(k+'.step'))).solids().vals()
    assert len(b)==len(a)
    out={}
    for s,r in zip(b,a):
        v=s.BoundingBox()
        assert s.isValid() and abs(s.Volume()-float(r['volume']))<1e-4
        assert max(abs(x-y) for x,y in zip((v.xmin,v.ymin,v.zmin,v.xmax,v.ymax,v.zmax),map(float,r['bound'].split())))<1e-4
        out[r['id']]=s
    return out
def volume(a,b):
    p=a.BoundingBox()
    q=b.BoundingBox()
    if any(getattr(p,c+'max')<getattr(q,c+'min') or getattr(q,c+'max')<getattr(p,c+'min') for c in 'xyz'):return 0
    return a.intersect(b).Volume()
def pairs(seq):
    return sum(volume(a,b)>1e-6 for a,b in seq)
desk,tools,gauges=[solids(n) for n in ('desk','desk_tools','approach')]
expected={r['test']:r for r in read('enclosure')}
assert (len(desk),len(tools),len(gauges))==(40,14,18)
for which,data in [('full desk',itertools.combinations(desk.values(),2)),('tools',itertools.combinations(tools.values(),2)),('tools to parts',itertools.product(tools.values(),desk.values()))]:
    assert pairs(data)==int(expected[which]['hits'])==0
print('40 stationary parts, 14 tool positions. All 780 + 91 + 560 pairs clear at the modeled poses.')
shield=desk['G_shield']
for channel in 'CDMVHX':
    key = channel+'_finger'
    v=volume(shield,gauges[key])
    assert abs(v-float(expected['inhibit '+key]['mm3']))<.0001
    assert abs(v-math.pi*13**2*1.5)<.0001
    assert abs(shield.distance(desk[channel+'_lamp'])-4)<.0001
print('All six normal finger gauges intersect shield. Witness gap 4 mm. No interlock proof.')
screws=[s for k,s in desk.items() if k.startswith('G_screw')]
for d,y in [(0,0),(.20,0),(.32,0),(.20,.20),(.22,.22)]:
    n=pairs(itertools.product([s.translate((d,y,0)) for s in screws],[shield,desk['face'],desk['lid']]))
    gap=.30-math.hypot(d,y)
    assert n==(0 if gap>0 else 12)
    if y==0:assert n==int(expected[f'alignment {float(d)}']['hits'])
    else:print(f'XY screw offset {d:.2f} each gives {gap:.4f} mm radial spare and {n}/12 plate hits.')
# Static sockets end inside the enclosure. Translate toward the exterior along the same axis.
sockets=[s.translate((0,0,-70)) for k,s in tools.items() if k.startswith('G_socket')]
assert len(sockets)==4 and pairs(itertools.product(sockets,[desk['case']]))==4
print('All four sockets intersect the back at 70 mm axial withdrawal with case fitted. Seated clearance only. No service approval.')

