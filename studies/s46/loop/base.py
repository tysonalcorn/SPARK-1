# SPDX-License-Identifier: MIT
from pathlib import Path
import cadquery as cq,zipfile,io,csv,sys,hashlib,math
cq.Shape._bool_op.__defaults__=(False,)
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../../S45-QA/studies/s45/collar/draft.zip')
def load(p):
 z=zipfile.ZipFile(p)
 return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
D=load(p)
def bb(v):
 b=v.BoundingBox()
 return tuple(round(a,5)for a in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def B(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cyl(x,z,r,y,Y):return cq.Solid.makeCylinder(r,Y-y,(x,y,z),(0,1,0))
def near(a,b,t=0.0001):return all(a[i+3]>b[i]-t and b[i+3]>a[i]-t for i in range(3))
def table(name,header,rows):
 with open(name,'w',newline='') as fp:
  w=csv.writer(fp);w.writerow(header.split());w.writerows(rows)
