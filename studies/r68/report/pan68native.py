# SPDX-License-Identifier: MIT
"""Compare frozen G66 OEM envelope solids with the EE67 5 mm lifted lower pan. Desk study only."""
import csv,io,hashlib,sys,os,tempfile
from pathlib import Path
from zipfile import ZipFile
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
g,e=map(Path,sys.argv[1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(g)=='85f2e923cfbfe5535412f5c7f5ea92557c14e4890150eba0405d60d0d6f50443'
assert sha(e)=='f29aa508026db7b9af44ad9e6015513dfbdd1f219320913cf765720af7991a04'
def read(z,n):
 b=z.read(next(k for k in z.namelist() if k.endswith('/'+n)))
 print(n,hashlib.sha256(b).hexdigest())
 return b
def dims(s):
 b=s.BoundingBox()
 return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def match(z,n,shapes,key):
 rows=list(csv.DictReader(io.StringIO(read(z,n+'.csv').decode())))
 a={}
 for s,r in zip(shapes,rows,strict=True):
  assert s.isValid() and abs(s.Volume()-float(r[key]))<.002,(r['id'],s.Volume(),r[key])
  assert max(abs(x-y)for x,y in zip(dims(s),map(float,r['bounds'].split())))<.002,r['id']
  a[r['id']]=s
 print(n,len(a),'solid labels, volumes and bounds matched')
 return a
with ZipFile(e)as z,tempfile.TemporaryDirectory()as d:
 n='S_transfer0'
 p=Path(d)/(n+'.step');p.write_bytes(read(z,p.name))
 sky=cq.importers.importStep(str(p)).val()
 a=match(z,n,sky.Solids(),'volume')
b=a['D58_base']
def vol(x,y):return sum(abs(q.Volume())for q in x.intersect(y).Solids())
def pose(x,direction,u,yaw):
 # Pan only. z-axis rotation about pan centerline, before rearward translation.
 return b.rotate((-13.5,0,108.5),(-13.5,0,109.5),direction*yaw).translate((-x,direction*u,0))
with ZipFile(g)as z:
 for layout,name in [('A','new'),('B','option')]:
  q=match(z,name,cq.Shape.importBrep(io.BytesIO(read(z,name+'.brep'))).Solids(),'mm3')
  for side,s in [('LB',1),('RB',-1)]:
   unit=q[side+'_housing']
   print(layout,side,'seated longitudinal overlap mm',round(min(dims(b)[3],dims(unit)[3])-max(dims(b)[0],dims(unit)[0]),3),'transverse gap mm',round((dims(unit)[1] if s>0 else -dims(unit)[4])-83,3))
   # At the rear motor compare the actual nominal gauge, then its end face with
   # 1 mm extra tail and 0.35 mm placement error, both into the access aisle.
   for inset,dy,angle in [(0,0,0),(0,2,0),(1.35,2,0),(1.35,1,.2),(1.35,1,.35)]:
    m=unit.translate((0,-inset*s,0))
    h=[round(vol(m,pose(x,s,dy,angle)),4)for x in (0,50,150,250,350)]
    print('tail offset',inset,'lateral',dy,'yaw',angle,'overlap mm3 at 0/50/150/250/350 mm',h)
print('Local stress poses only. A positive common volume invalidates this pose. No whole-vehicle or service release.')
