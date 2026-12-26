# SPDX-License-Identifier: MIT
import cadquery as cq,zipfile,io,math,csv,hashlib,sys
from pathlib import Path
cq.Shape._bool_op.__defaults__=(False,)
def load(p):
 with zipfile.ZipFile(p)as z:
  return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def write(n,h,r):
 with open(n+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(r)
def bb(v):
 b=v.BoundingBox()
 return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def text(t):return ' '.join(str(round(v,5))for v in t)
def near(a,b,p=.00001):return all(a[i+3]>b[i]-p and b[i+3]>a[i]-p for i in range(3))
def save(path,D):
 f=io.BytesIO();cq.Compound.makeCompound(list(D.values())).exportBrep(f)
 with zipfile.ZipFile(path,'w',8)as z:z.writestr('order.txt','\n'.join(D)+'\n');z.writestr('assembly.brep',f.getvalue())
