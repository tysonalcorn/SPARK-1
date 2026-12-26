"""R47 independent OCCT checks. Run from review folder with CadQuery 2.7. No powered testing."""
import io,hashlib,zipfile,csv,math
from pathlib import Path
import cadquery as cq
from functools import lru_cache
from collections import Counter
p=Path('inputs/SPARK-1-L21-review.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
Z=zipfile.ZipFile(p)
def rows(n):return list(csv.DictReader(io.StringIO(Z.read(n+'.csv').decode())))
def unpack(n):
    z=zipfile.ZipFile(io.BytesIO(Z.read(n+'.zip')))
    names=z.read('order.txt').decode().splitlines()
    bodies=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(set(names))==len(names)==len(bodies)
    return dict(zip(names,bodies))
@lru_cache(None)
def box(shape):
    b=shape.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def vol(a,b):
    u,v=box(a),box(b)
    if any(u[i]>=v[i+3]-1e-6 or v[i]>=u[i+3]-1e-6 for i in range(3)):return 0
    return sum(abs(s.Volume())for s in a.intersect(b).Solids())
def axis(x,y,z1,z2,r):
    return cq.Solid.makeCylinder(r,abs(z2-z1),(x,y,min(z1,z2)))
def report(n,header,records):
    with open(n+'.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split()+['release'])
        for r in records:w.writerow(list(r)+[0])

import tempfile
from collections import Counter
def archive(n,h):
 f=Path('inputs')/('SPARK-1-'+n+'-review.zip')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h
 return zipfile.ZipFile(f)
A=archive('S43-L21','1311fa285391f181fc99232c5a265f3550c0624326b6b6af9c59c17470f2d44d')
E=archive('EE43','ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce')
I=unpack('integration')
T=list(csv.DictReader(io.StringIO(A.read('bay43.csv').decode())))
with tempfile.TemporaryDirectory()as d:
 f=Path(d)/'narrow.step'
 f.write_bytes(E.read('hardware/electrical/ee43/results/narrow.step'))
 tall,plug=cq.importers.importStep(str(f)).val().Solids()
 assert tall.isValid() and plug.isValid()
 print('STEP readback',box(tall),box(plug))
 b={r['id']:r for r in rows('S43') if r['id'] in I and r['group']not in ('02-carriers','03-battery')}
 upper={r['id']for r in rows('mass')}
 obs={k:q for k,q in I.items()if k in b or k in upper}
 for name,q in [('tall',tall),('tall plug',plug)]:
  res={n:a for n,s in obs.items() if (a:=vol(q,s))>1e-5}
  print(name,len(res),res if len(res)<4 else 'lower')
  assert len(res)==int(next(r['contacts']for r in T if r['case']==name))
 for dz in [0,-10,-20,-25,-35,-40,-41,-45]:
  shifted=plug.translate((0,0,dz))
  hits={n:round(a,5)for n,s in obs.items() if(a:=vol(shifted,s))>1e-5}
  print('Plug dz',dz,'driver mm3',hits.get('rotary_driver',0),'other hits',len(set(hits)-{'rotary_driver'}))
 for dy in [-42,-37,-33,33,37,42]:
  shifted=plug.translate((0,dy,0))
  hits={n:round(a,5)for n,s in obs.items() if(a:=vol(shifted,s))>1e-5}
  print('Plug dy',dy,'driver min gap',round(shifted.distance(I['rotary_driver']),4),'other overlaps',len(set(hits)-{'rotary_driver'}),'examples',sorted(hits)[:2])
 print('Holding all other items fixed. No pack relocation permission or supported lift.')

