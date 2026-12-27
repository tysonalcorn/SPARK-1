# SPDX-License-Identifier: MIT
"""Original unpowered sizing gauges, CAD geometry only. Not manufacturer models."""
from common import *
import cadquery as cq,math,numpy as np
from itertools import combinations,product
cq.Shape._bool_op.__defaults__=(False,)
V=cq.Vector
def box(x,y,z,a,b,c):return cq.Solid.makeBox(a,b,c,(x,y,z))
def CY(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z),(0,1,0))
def hub(x,y,z,r,b,h):return CY(x,y,z,r,h).cut(CY(x,y-.01,z,b,h+.02))
from functools import lru_cache
@lru_cache(maxsize=5000)
def dims(v):
 b=v.BoundingBox()
 return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def clash(a,b):
 x=dims(a);y=dims(b)
 if any(np.minimum(x[3:],y[3:])-np.maximum(x[:3],y[:3])<1.e-6):return 0.
 return sum(abs(s.Volume())for s in a.intersect(b).Solids())
def emit(tag,parts):
 q=cq.Compound.makeCompound(list(parts.values()))
 assert len(q.Solids())==len(parts) and q.isValid()
 q.exportBrep(str(out/(tag+'.brep')));q.exportStep(str(out/(tag+'.step')))
 save(tag,[dict(id=k,mm3=t.Volume(),extents=' '.join('%.6f'%v for v in dims(t)))for k,t in parts.items()])
def acquire(tag):
 d=cq.Shape.importBrep(str(out/(tag+'.brep'))).Solids()
 return dict(zip([r['id'] for r in rows(tag)],d,strict=True))
def inputs():
 b={}
 for name in ['low','rail']:
  solids=cq.Shape.importBrep(str(basis/(name+'.brep'))).Solids()
  for t,p in zip(src(name),solids,strict=True):
   assert max(abs(dims(p)-np.array(list(map(float,t['bounds'].split())))))<.001
   b[t['id']]=p
 assert len(b)==178
 return b
