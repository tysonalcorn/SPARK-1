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

def archive(name,digest):
 f=Path('inputs')/name
 assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
 return zipfile.ZipFile(f)
def parse(b):return list(csv.DictReader(io.StringIO(b.decode())))
S=archive('SPARK-1-S43-review.zip','94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f')
old=archive('SPARK-1-L20-review.zip','0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878')
def items(f,ids=None):
 if ids is None:ids=f.read('order.txt').decode().splitlines()
 return dict(zip(ids,cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
o=items(zipfile.ZipFile(io.BytesIO(old.read('table.zip'))))
oldneck={r['id']:o[r['id']]for r in rows('L20') if not r['role'].startswith('bench')}
M=parse(Path('inputs/parts.csv').read_bytes())
a=items(archive('assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc'),[r['position']for r in M])
lower={r['position']+'-'+r['id']:a[r['position']] for r in M if r['revision']!='L3'}
print(len(oldneck),len(lower))
assert len(lower)==1257 and len(oldneck)==730
res=[]
for name,x in oldneck.items():
 for target,y in lower.items():
  if(h:=vol(x,y))>1e-5:res.append([name,target,h])
print('Direct clashes',len(res))
report('direct','neck old_body volume_mm3',res)
b=items(zipfile.ZipFile(io.BytesIO(S.read('studies/s43/results/paired-body.zip'))))
print('Reimported stepped',len(b))
assert len(b)==1977
prior={k:v for k,v in b.items()if not k.startswith('S43-')}
tests=0;bad=[]
for k,q in b.items():
 if not k.startswith('S43-'):continue
 u=box(q)
 for name,target in prior.items():
  v=box(target)
  if all(min(u[d+3],v[d+3])-max(u[d],v[d])>1e-5 for d in range(3)):
   tests+=1
   if(x:=vol(q,target))>1e-5:bad.append([k,name,x])
 prior[k]=q
print('Stepped positive pairs',len(bad),'of',tests)
for pin in [k for k in b if k.startswith('S43-pin')]:
 for dx in [.05,.10]:
  q=b[pin].translate((dx,0,0))
  print(pin,dx,[(k,round(x,6))for k,u in b.items() if k!=pin and(x:=vol(q,u))>1e-5])
print('No assembly or restraint authorization.')

