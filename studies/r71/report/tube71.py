# SPDX-License-Identifier: MIT
"""L48 diagnostic cross-key, brake and backup. Read-only CadQuery 2.7.0."""
import csv,math,sys,itertools
from pathlib import Path
import cadquery as cq
p=Path(sys.argv[1])
def common(a,b):
    return sum(abs(s.Volume())for s in a.intersect(b).Solids())
def coords(s):
    b=s.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
for tag in ('tube48','rim48','loom48','lift48'):
    path=p/(tag+'.step')
    if not path.is_file():continue
    model=cq.importers.importStep(str(path)).val()
    assert model.isValid()
    parts=list(model.Solids())
    assert all(t.isValid() for t in parts)
    print(tag,len(parts),'valid STEP solids')
    if (p/(tag+'.brep')).is_file():
        b=cq.Shape.importBrep(str(p/(tag+'.brep')))
        assert b.isValid() and len(b.Solids())==len(parts)
        for t,v in zip(parts,b.Solids()):
            assert abs(t.Volume()-v.Volume())<1e-5
            assert max(abs(x-y) for x,y in zip(coords(t),coords(v)))<1e-4
    if tag!='tube48':continue
    with (p/'tube48.csv').open()as f:
        items={r['id']:(s,r['bounds'])for r,s in zip(csv.DictReader(f),parts,strict=True)}
    assert all(max(abs(x-float(y))for x,y in zip(coords(s),b.split()))<.006 for s,b in items.values())
    key,shaft,body,hub,tube,plate=(items[k][0] for k in ('crossKey','boredAxle','BFK551','brakeHub','throughTube','plate'))
    for z in (0,-10,-25,-45,-70):
        assert common(key.translate((0,0,z)),shaft)<1e-6
    print('Isolated aligned primary slot accepts five axial key positions.')
    # The corner of the 6 mm key at radius x=15.8 first reaches the 3.05 mm half-width.
    limit=math.degrees(math.asin(3.05/math.hypot(15.8,3))-math.atan2(3,15.8))
    print('Centered clocking bound from nominal corner %.5f degrees'%limit)
    for yaw in (.18,.20,-.20):
        k=key.rotate((0,0,0),(0,0,1),yaw)
        v=common(k,shaft)
        print('Relative clocking %+.2f deg, analytic key interference %.6f mm3'%(yaw,v))
        assert (v>1e-5)==(abs(yaw)>.18)
    for dx in (0,.20,.21,-.21):
        v=common(hub.translate((dx,0,0)),body)
        hit=common(tube.translate((dx,0,0)),plate)
        print('Radial %+.2f mm, hub/body %.6f, tube/plate %.6f mm3'%(dx,v,hit))
        assert (v>1e-5)==(abs(dx)>.20) and hit<1e-6
print('Clearance proxies only. No arrest or service release.')
