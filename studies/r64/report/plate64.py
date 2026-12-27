# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
# Optional CadQuery replay using project geometry in pinned G61, EE62 and EE63 only.
import cadquery as cq
import hashlib,zipfile,io
from itertools import product
g,prior,bus=map(Path,sys.argv[1:])
d=bus/'tables'
for a in (prior/'primary.step',prior/'tables'/'primary.csv',g/'G61.zip'):
 sha=hashlib.sha256(a.read_bytes()).hexdigest()
 assert any(i['sha256']==sha for i in read(bus,'context'))
 print(a.name,sha)
with zipfile.ZipFile(g/'G61.zip')as z:
 K=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
for r in read(d,'retire'):
 if r['host']=='G61':del K[r['id']]
for r,part in zip(read(prior/'tables','primary'),cq.importers.importStep(str(prior/'primary.step')).val().Solids(),strict=True):
 K['rail_'+r['id']]=part
def box(h):
 b=h.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def overlap(a,b):
 return all(min(a[j+3],b[j+3])>max(a[j],b[j])+1e-4 for j in range(3))
def common(a,b):return sum(t.Volume()for t in a.intersect(b).Solids())
def shift(part,cy,cz,s,r):
 return part.rotate((0,cy,cz),(1,cy,cz),r).translate((0,s,s))
BB={k:box(v)for k,v in K.items()}
items={}
for row in read(d,'inset'):
 a,b,c,x,y,z=map(float,row['bounds'].split())
 items[row['id']]=cq.Solid.makeBox(x-a,y-b,z-c,(a,b,c))
# Each independent pair leaning inward, starting from the box centers.
for key in ['D0','D1','CF']:
 a,b=(items[key+idx]for idx in '01')
 c,h=a.Center(),b.Center()
 def local(p,s,r):return shift(p,p.Center().y,p.Center().z,s,r)
 print(key,'opposed volume mm3',round(common(local(a,2,-1),local(b,-2,1)),3))
# A single rigid transform preserves inter-box fit. Require all adjacent structures clear.
for style in ['single','shared']:
 seen=[]
 for dy,r in [(0,0)]+list(product((-2,2),(-1,0,1))):
  for name,p in items.items():
   v=local(p,dy,r) if style=='single' else shift(p,222.5,275,dy,r)
   B=box(v)
   for k,b in BB.items():
    if overlap(B,b):
     a=common(v,K[k])
     if a>1e-4:seen.append((dy,r,name,k,round(a,3)))
 print(style,'42 placements vs',len(BB),'retained host solids. Contacts',len(seen),seen[:10])
 if style=='single':assert not seen

