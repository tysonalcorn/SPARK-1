# SPDX-License-Identifier: MIT
"""Optional read-only digital cross-fit. CadQuery 2.7. Supply S61-C.zip native exchange then EE65 project review ZIP.
The EE65 U-series transfer is overlaid as a test, never an issued hardware combination.
"""
from zipfile import ZipFile
from io import BytesIO,StringIO
from pathlib import Path
import csv,sys,hashlib,tempfile
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def box(x):
 b=x.BoundingBox()
 return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def read(f):
 b=Path(f).read_bytes()
 assert hashlib.sha256(b).hexdigest() in ('789b88f0d11e5a2e8caac88382ca51079aeb2ee7f350acf923bea2f1aa76b935','740952d54d27880afb5b9a65cd1ea9a4fc780345e86d81b1e68c29a3679facab')
 print('input SHA256',hashlib.sha256(b).hexdigest())
 return ZipFile(BytesIO(b))
with read(sys.argv[1])as z:
 A=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
with read(sys.argv[2])as z,tempfile.TemporaryDirectory()as t:
 q=next(k for k in z.namelist()if k.endswith('/U_transfer0.step'))
 b=Path(t)/'fixture.step';b.write_bytes(z.read(q))
 view=cq.importers.importStep(str(b)).val().Solids()
 tab=list(csv.DictReader(StringIO(z.read(q.replace('U_transfer0.step','tables/U_transfer0.csv')).decode())))
 assert len(tab)==len(view)
 B={}
 for r in tab:
  i=min(range(len(view)),key=lambda j:sum(abs(x-y)for x,y in zip(box(view[j]),map(float,r['bounds'].split()))))
  p=view.pop(i)
  assert max(abs(x-y)for x,y in zip(box(p),map(float,r['bounds'].split())))<.0001
  B[r['id']]=p
print('native and transfer counts',len(A),len(B))
for name in ('D58_pack','D58_base','strap0','strap1'):
 assert abs(box(A.pop(name))[2]+5-box(B[name])[2])<.001
clips=[k for k in A if k.startswith('Pclip')]
assert len(clips)==4
for k in clips: A.pop(k)
pairs=[(k,q,box(q)) for k,q in A.items()if box(q)[2]<157]
def common(a,b):return sum(abs(s.Volume())for s in a.intersect(b).Solids())
for d in (0,250,500):
 hits=[];tested=0
 for n,s in B.items():
  p=s if n.startswith(('inner','outer','nut','tower','stop')) else s.translate((-d,0,0))
  a=box(p)
  for k,q,b in pairs:
   if min(min(a[i+3],b[i+3])-max(a[i],b[i])for i in range(3))<=.00001:continue
   tested+=1
   v=common(p,q)
   if v>1e-4:hits.append((n,k,round(v,2)))
 print('transfer',d,'narrow pairs',tested,'overlaps',len(hits),hits[:12])
for sign,key in ((1,'LB_motor'),(-1,'RB_motor')):
 joint=B['joint'+str(sign)]
 for Y in (0,.5,.6,1.):
  print('offset outward',key,Y,'intersection',round(common(joint.translate((0,Y*sign,0)),A[key]),4))
 for mm in (18,30):
  gauge=cq.Solid.makeBox(26,mm,16,(-211,85-mm if sign>0 else -85,67))
  print('axial plug on',key,'depth',mm,'overlap seated / lifted mm3',*(round(common(joint.translate((0,0,h)),gauge),4) for h in (-5,0)))

