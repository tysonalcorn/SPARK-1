# SPDX-License-Identifier: MIT
"""Inert bend envelopes from rear face of the terminal reservation to inboard connector study.
No electrical topology, ampacity or supplier bend approval is implied."""
from assembly import *
D=load(Path('split/S46-split.zip').read_bytes())
B={k:bbox(v)for k,v in D.items()}
J={};rows=[]
def arc(y,r,X):
 # circular sweep in XZ, tangent to horizontal and vertical segments
 A=cq.Vector(-162,y,321)
 b=cq.Vector(X+r,y,321);c=cq.Vector(X,y,321-r)
 d=cq.Vector(X,y,231)
 mid=cq.Vector(X+r-r*math.sqrt(.5),y,321-r+r*math.sqrt(.5))
 path=cq.Wire.assembleEdges([cq.Edge.makeLine(A,b),cq.Edge.makeThreePointArc(b,mid,c),cq.Edge.makeLine(c,d)])
 return path
def check(k,q,extra,r,x):
 assert q.isValid()
 hits=[];nearby=[];b=bbox(q)
 for t,v in D.items():
  if not near(b,B[t],1.5) or t.endswith('_space'):continue
  vv=common(q,v) if near(b,B[t])else 0
  if vv>1e-4:hits.append(t)
  nearby.append((q.distance(v),t))
 near_mm,name=min(nearby,default=(1e4,'unbounded'))
 rows.append([k,x,r,extra,len(nearby),len(hits),' '.join(hits),round(near_mm,6),name,0])
for side,sg in [('L',1),('R',-1)]:
 for x,r in [(-207,24),(-207,30),(-213,36)]:
  for od in [7,10]:
   for yy in [203,229]:
    y=sg*yy
    a=arc(y,r,x)
    q=cq.Workplane('YZ',origin=(-162,y,321)).circle(od/2).sweep(a).val()
    k=side+'_path'+str(yy)
    check(k,q,od,r,x)
    if (x,r,od)==(-207,30,7):J[k]=q
  block=cq.Solid.makeBox(22,52,22,(x-11,190 if sg==1 else -242,209))
  check(side+'_boot',block,0,r,x)
  if (x,r)==(-207,30):J[side+'_boot']=block
wr('split-routes','id X bend_R OD near_count hits obstacles nearest_mm nearest_object_or_far release',rows)
save(Path('split/lead-reserves.zip'),J)
print(len(rows),[r[:7]for r in rows if r[5]],flush=True)

