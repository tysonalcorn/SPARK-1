# SPDX-License-Identifier: MIT
import io,zipfile,hashlib,csv,math,ast,itertools
from pathlib import Path
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
P=Path(__file__).resolve().parent
def source(name,h):
 b=(P/'inputs'/name).read_bytes()
 assert hashlib.sha256(b).hexdigest()==h
 return zipfile.ZipFile(io.BytesIO(b))
l=source('SPARK-1-L23-review.zip','8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39')
g=source('SPARK-1-G45-frozen.zip','da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136')
def table(n,archive=l):
 return list(csv.DictReader(io.StringIO(archive.read(n).decode())))
def save(name,h,rows):
 with (P/name).open('w',newline='')as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(h.split()+['release'])
  for r in rows:w.writerow([*r,0])
def model(n,archive=l):
 d=zipfile.ZipFile(io.BytesIO(archive.read(n)))
 keys=d.read('order.txt').decode().splitlines()
 solids=cq.Shape.importBrep(io.BytesIO(d.read('assembly.brep'))).Solids()
 assert len(set(keys))==len(keys)==len(solids)
 return dict(zip(keys,solids))
def bounds(q):
 b=q.BoundingBox()
 return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def ov(a,b):
 return all(min(a[i+3],b[i+3])-max(a[i],b[i])>1e-5 for i in range(3))
def vol(q):return sum(abs(v.Volume())for v in q.Solids())
def touch(q,s):
 return vol(q.intersect(s)) if ov(bounds(q),bounds(s)) else 0
def clean(n):
 k,_,t=n.partition('-')
 return t if k.isdecimal()else n
def A():
 a=model('draft.zip')
 assert len(a)==2013
 return a

