# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
# Optional head comparison. Original L40 archive required. CadQuery 2.7.
import cadquery as cq
import io,zipfile
l=Path(sys.argv[1])
with zipfile.ZipFile(l/'G61L40.zip')as z:
 K=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
Q=read(l,'G61fit40')
assert all(t['part'] in K and int(t['n'])==len(K)for t in Q)
print('Native scene, candidate IDs',len(K),len(set(t['part']for t in Q)),flush=True)
print('Native valid solid checks',sum(o.isValid()for o in K.values()),flush=True)
def bb(s):
 b=s.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
B={k:bb(v)for k,v in K.items()}
checks=0;bad=[]
for t in Q:
 k=t['part'];a=B[k]
 for j,b in B.items():
  if j==k or any(min(a[i+3],b[i+3])<=max(a[i],b[i])+1e-6 for i in range(3)):continue
  checks+=1
  v=sum(u.Volume()for u in K[k].intersect(K[j]).Solids())
  if v>1e-4:bad.append((k,j,round(v,6)))
print('Directed comparisons with positive bounding overlap',checks,'positive intersections',len(bad),bad[:12])

