# SPDX-License-Identifier: MIT
"""Read-only comparison of loose S66 STEP and OCCT BREP pairs. CadQuery 2.7."""
from pathlib import Path
import sys,math,itertools
import cadquery as cq
def bounds(s):
    b=s.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def overlaps(a,b):
    x,y=bounds(a),bounds(b)
    return all(max(x[d],y[d])+1e-6<min(x[d+3],y[d+3])for d in range(3))
def common(a,b):
    return sum(abs(k.Volume())for k in a.intersect(b).Solids())
def same(a,b):
    return all(abs(i-j)<1e-4 for i,j in zip(bounds(a),bounds(b))) and abs(a.Volume()-b.Volume())<1e-5
path=Path(sys.argv[1])
total=0
for p in sorted(path.glob('*.step')):
    u=cq.importers.importStep(str(p)).val()
    if not p.with_suffix('.brep').is_file():
        assert u.isValid()
        native=u.Solids()
        assert len(native)==dict(compact_lever=27,offset_gate=28,return66=2)[p.stem]
        assert all(s.isValid()for s in native)
        print(p.stem,len(native),'valid STEP occurrences')
        total+=len(native)
        if p.stem=='return66':
            c=common(*native)
            print('Return overlap %.6f mm3'%c)
            assert abs(c-266.775372)<1e-5
        if p.stem=='offset_gate':
            for a,b in itertools.combinations(native,2):
                if overlaps(a,b):assert common(a,b)<1e-5
            print('378 offset pairs at one pose below 1e-5 mm3')
        continue
    v=cq.Shape.importBrep(str(p.with_suffix('.brep')))
    assert u.isValid() and v.isValid()
    step=u.Solids(); native=v.Solids()
    for s in native:
        t=next(t for t in step if same(t,s))
        step.remove(t)
    assert not step
    total+=len(native)
    print(p.stem,len(native),'matched')
    if p.stem=='return66':
        c=common(*native)
        print('Return overlap %.6f mm3'%c)
        assert abs(c-266.775372)<1e-5
    if p.stem=='offset_gate':
        pairs=list(itertools.combinations(native,2))
        assert len(pairs)==378
        for a,b in pairs:
            if overlaps(a,b):assert common(a,b)<1e-5
        print('378 offset pairs at one pose below 1e-5 mm3')
print('Total solid occurrences across checked views',total)
