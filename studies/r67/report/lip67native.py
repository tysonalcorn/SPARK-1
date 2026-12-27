# SPDX-License-Identifier: MIT
"""Read S62 output and G65 result trees. Project solids only. CadQuery 2.7. No machine output."""
import csv,sys,io,math,hashlib
from pathlib import Path
from zipfile import ZipFile
import cadquery as cq
S,G=map(Path,sys.argv[1:]);cq.Shape._bool_op.__defaults__=(False,)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(tag):
 d=S/(tag+'-lower.zip')
 file=(G/'G65.zip') if tag.startswith('T4') else d
 with ZipFile(file)as h:
  names=h.read('order.txt').decode().splitlines()
  a=dict(zip(names,cq.Shape.importBrep(io.BytesIO(h.read('assembly.brep'))).Solids(),strict=True))
 if tag=='T4trim':
  with (G/'trim.csv').open()as t:
   c=list(csv.DictReader(t))
  delta=cq.Shape.importBrep(io.BytesIO((G/'trim.brep').read_bytes())).Solids()
  for r,u in zip(c,delta,strict=True):
   assert r['id'] in a and abs(float(r['mm3'])-u.Volume())<1e-4
   ext=u.BoundingBox(); bb=(ext.xmin,ext.ymin,ext.zmin,ext.xmax,ext.ymax,ext.zmax)
   assert max(abs(i-float(j))for i,j in zip(bb,r['bounds'].split()))<1e-4
   a[r['id']]=u
  print('trim replacement',len(delta),'sha256',digest(G/'trim.brep'))
 if tag.startswith('T4'):assert len([k for k in a if k.startswith('T_')])==100
 assert len(a)==len(names)
 print(tag,'count',len(a),'sha256',digest(file))
 return a
for tag in ('UK','CK','UR','CR','T4','T4trim'):
 parts=load(tag);low={k:v for k,v in parts.items() if v.BoundingBox().zmin<35}
 assert len([k for k,v in low.items() if v.BoundingBox().zmin<1])==4
 for sign,ax in ((1,-198),(-1,176)):
  for h in (6.35,12.70):
   # Upper floor starts 55 mm beyond low axle. 31.75 gap ends there.
   theta=math.degrees(math.asin(h/374))
   high=cq.Solid.makeBox(600,900,h+100,cq.Vector(0 if sign>0 else -600,-450,-100))
   lower=cq.Solid.makeBox(600,900,100,cq.Vector(-631.75 if sign>0 else 31.75,-450,-100))
   hits=[]
   for key,b in low.items():
    shape=b.translate((-ax,0,-75)).rotate((0,0,0),(0,1,0),-sign*theta).translate((-55*sign,0,75))
    bb=shape.BoundingBox()
    if bb.zmin>=h-1e-6:continue
    for name,floor in [('high',high),('low',lower)]:
     if name=='low'and bb.zmin>=-1e-6:continue
     if name=='high'and (bb.xmax<0 if sign==1 else bb.xmin>0):continue
     v=shape.intersect(floor).Volume()
     if v>1e-5:hits.append((key,name,round(v,3)))
   print(tag,'lower axle',ax,'rise',h,'hits mm3',sorted(hits))

