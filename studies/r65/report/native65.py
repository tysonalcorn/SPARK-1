# SPDX-License-Identifier: MIT
"""Optional read-only exact G62 replay with CadQuery 2.7.0. Input is the separately held original G62 archive."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from io import BytesIO,StringIO
import csv,sys,math,cadquery as cq
p=Path(sys.argv[1]);assert sha256(p.read_bytes()).hexdigest()=='1f0186243bc0e1b4b2a9785750993bc84be48769cecb12502710a38f20e17a30'
with ZipFile(p)as z:
 def rd(f):return z.read('studies/g62/results/'+f)
 data=list(csv.DictReader(StringIO(rd('corner.csv').decode())))
 with ZipFile(BytesIO(rd('G62.zip')))as g:
  a=cq.Shape.importBrep(BytesIO(g.read('assembly.brep')))
  whole=dict(zip(g.read('order.txt').decode().splitlines(),a.Solids(),strict=True))
assert len(whole)==2411
def lim(o):
 b=o.BoundingBox()
 return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def common(a,b):
 return sum(s.Volume() for s in a.intersect(b).Solids())
def close(a,b):
 return all(i<j-1e-5 and k<l-1e-5 for i,j,k,l in zip(a,b[3:],b,a[3:]))
box={k:lim(v)for k,v in whole.items()}
for r in data:
 k=r['id']
 assert max(abs(float(x)-y)for x,y in zip(r['bounds'].split(),box[k]))<2e-5,k
 assert abs(whole[k].Volume()-float(r['mm3']))<1e-4,k
print('G62 bodies, RF checked extents and volumes',len(whole),len(data))
print('extents mm',*(round(x,2)for x in lim(a)))
def overlaps(q,exclude):
 b=lim(q);z=[]
 for k,y in box.items():
  if k in exclude or not close(y,b):continue
  v=common(whole[k],q)
  if v>1e-4:z.append((k,round(v,2)))
 return sorted(z)
for side in ['RF','RB','LF','LB']:
 k=side+'_'
 def item(n):return whole[k+n]
 def span(n):return sorted(abs(x)for x in box[k+n][1::3])
 hardware=('BFK06','arbor','nose','tail','roller','snap','face','tab','stand49','stand71','clamp49','clamp71','anchor131','anchor150','liner131','liner150','pad131','pad150')
 d=set(k+i for i in hardware)
 penetration=span('BFK06')[1]-span('arbor')[0]
 assert abs(penetration)<1e-6
 sign=-1 if side[0]=='R' else 1
 x=box[k+'tire'][0]+75
 q=cq.Solid.makeCylinder(43.5,43.2,(x,sign*span('cheek')[1],75),(0,sign,0))
 hits=overlaps(q,d)
 print(side,'axial penetration into brake housing mm',round(penetration,3),'outboard BFK06 conflicts',hits)
 # Positive radial motion toward axle. Rigid package with no new spring, measured against the same stationary tread envelope.
 center=item('roller').Center()
 dx=x-center.x;dz=75-center.z
 c=math.hypot(dx,dz)
 assert abs(c-87)<1e-4
 for trav in [.1,.6,1.3]:
  touch=[]
  for part in ('face','tab','nose','tail','BFK06','stand49','stand71','clamp49','clamp71'):
   q=item(part).translate((trav*dx/c,0,trav*dz/c))
   obs=overlaps(q,d)
   touch.extend((part,key,v)for key,v in obs)
  print(side,'inward mm',trav,'fixed host interference',touch)
move=whole['RF_motor'].translate((0,18,0))
print('opposing motor interference at +18 mm inboard travel',round(common(move,whole['LF_motor']),2))
print('No credit for attachment, wiring, preload, guard clearance or stopping.')

