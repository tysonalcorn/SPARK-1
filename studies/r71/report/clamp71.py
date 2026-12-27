# SPDX-License-Identifier: MIT
"""EE71 and G70 seated diagnostic, in mm. No authorization to manufacture or install."""
from pathlib import Path
import sys,csv,math,itertools
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
g,e=map(Path,sys.argv[1:])
def read(p,n):
    with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def bounds(s):
    b=s.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def placed(prefix,d):
    guide=read(d if d==g else d/'tables',prefix)
    model=cq.importers.importStep(str(d/(prefix+'.step'))).val()
    assert model.isValid()
    out={}
    for q,s in zip(guide,model.Solids(),strict=True):
        assert all(abs(a-float(b))<1e-4 for a,b in zip(bounds(s),q.get('bound',q.get('extents')).split()))
        assert abs(s.Volume()-float(q.get('volume',q.get('mm3'))))<1e-5
        out[q['id']]=s
    return out
w=placed('station',g)['BTH'].translate((-198,0,0))
s=placed('installed',e)
new=placed('stagger',e)
excess=(sum(v.Volume()-s[k].Volume() for k,v in new.items()))*.0027
assert abs(excess-27.13932)<.0001
print('Six-piece replacement. Additional weight proxy %.5f g. Wheel center -198,232,75.'%excess)
def check(d,x):
    tire=w.translate((x,0,0))
    return {k:sum(abs(a.Volume())for a in m.intersect(tire).Solids())for k,m in d.items()
            if all(min(a,b)>max(c,d0)for a,b,c,d0 in zip(bounds(m)[3:],bounds(tire)[3:],bounds(m),bounds(tire)))}
hits=check(s,0)
assert len(hits)==3 and abs(sum(hits.values())-178.95995026)<1e-4
print('Unchanged overlaps mm3',*(k+' %.5f'%v for k,v in hits.items()))
for dx in (0,5,10):
    parts={**s,**new}
    assert sum(check(parts,dx).values())<1e-5
    dist=min(w.translate((dx,0,0)).distance(q) for q in parts.values())
    print('Revised installed carrier at wheel shift %d mm. Minimum tire separation %.5f mm'%(dx,dist))
print('No clearance credit for real terminations, flex, moving support, tools, attachment or combined design.')
