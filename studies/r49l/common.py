# SPDX-License-Identifier: MIT
from pathlib import Path
from hashlib import sha256
import zipfile,io,math,itertools,csv
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
root=Path(__file__).resolve().parent
src=root.parent/'SPARK-1-L24-review'
def check(p,h):
 b=p.read_bytes()
 assert sha256(b).hexdigest()==h
 return b
z=zipfile.ZipFile(io.BytesIO(check(src/'SPARK-1-L24-review.zip','a73fca1ec8e82d836b8e1b8a1d322f4b5fe50d1e98f7102de4f124d52d7a08ce')))
manifest=list(csv.DictReader(check(src/'SPARK-1-L24-FILES.csv','7d84a531328560958b18f213e7fd4207ffdd7cddcf0a61feb89d008a95308d76').decode().splitlines()))
assert len(manifest)==len(set(z.namelist()))==98
for r in manifest:
 b=z.read(r['file'])
 assert len(b)==int(r['bytes'])and sha256(b).hexdigest()==r['sha256']
check(root/'inputs/SPARK-1-L24-G46.csv','0a4454449f9dacfe76ccc4292495593886c77c1890586552e7341fb8dc7449e1')
def table(k):return list(csv.DictReader(io.StringIO(z.read(k+'.csv').decode())))
def asm(k):
 d=zipfile.ZipFile(io.BytesIO(z.read(k+'.zip')))
 names=d.read('order.txt').decode().splitlines()
 return dict(zip(names,cq.Shape.importBrep(io.BytesIO(d.read('assembly.brep'))).Solids(),strict=True))
def box(q):
 b=q.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def amount(q):return sum(abs(s.Volume())for s in q.Solids())
def hits(q,pool,omit=()):
 b=box(q);out=[]
 for k,(t,u)in pool.items():
  if k in omit:continue
  if all(min(u[j+3],b[j+3])>max(u[j],b[j])+1e-6 for j in range(3)):
   v=amount(q.intersect(t))
   if v>1e-5:out.append((k,round(v,6)))
 return out
def index(a):return {k:(v,box(v)) for k,v in a.items()}

