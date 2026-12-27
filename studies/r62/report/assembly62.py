# SPDX-License-Identifier: MIT
"""Optional original non-trimmed S57 STEP replay. CAD comparison only."""
from pathlib import Path
import csv,hashlib,sys
import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
s=Path(sys.argv[1]);p=s/'exchange'/'S57-reservation.step'
print(p.name,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
A=cq.importers.importStep(str(p)).val().Solids()
ids=list(csv.DictReader((s/'out'/'occurrences.csv').open()))
assert len(ids)==len(A)==len({r['id']for r in ids})==2068
print(len(A),'named records via manifest order',flush=True)
volume=0;delta=0;vbad=[];invalid=[];tol=.01
for r,a in zip(ids,A):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(a.wrapped,b,False,False)
 z=max(abs(float(r[k])-t) for k,t in zip('xyzXYZ',b.Get()))
 err=abs(float(r['v1_mm3'])-a.Volume())
 volume=max(volume,err);delta=max(z,delta)
 if not a.isValid():invalid.append(r['id'])
 if z>tol or err>max(.1,1e-5*a.Volume()):vbad.append((r['id'],round(z,5),round(err,5)))
print('max absolute AABB change mm %.6f, volume mm3 %.5f'%(delta,volume))
print('invalid',invalid,'bounds or volume sensitivity flags',vbad)
if vbad:
 import io,zipfile
 with zipfile.ZipFile(s/'out'/'S57.zip')as z:
  using=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
 for r,a in zip(ids,A):
  key=r['id']
  if key in {k[0] for k in vbad}:
   print(key,'native valid',using[key].isValid())
   for small in (1e-5,1e-7,1e-9):
    print('adaptive tolerance %.0e, absolute volume difference %.8f mm3'%(small,abs(a.Volume(small)-using[key].Volume(small))))
# The base is a single rectangular reservation. Test ±1 degree orientation
# errors and approach headroom using *only* the surrounding CAD solids.
m={r['id']:a for a,r in zip(A,ids)}
base=m.pop('X100M_box')
def inrange(a):
 b=a.BoundingBox()
 return b.zmin<232.99999 and b.zmax>.00001 and b.ymin<241 and b.ymax>-241 and b.xmin<237 and b.xmax>-245
retained={n:a for n,a in m.items() if inrange(a)}
for t in [.20,.25,.50,.75,1,-1]:
 q=base.rotate((-4,0,0),(-4,0,1),t)
 hits=[]
 for n,a in retained.items():
  v=sum(abs(u.Volume()) for u in q.intersect(a).Solids())
  if v>.0001:hits.append(n)
 print('nominal base yaw %+.2f deg'%t,len(hits),'clashes',','.join(sorted(hits))or 'none')

