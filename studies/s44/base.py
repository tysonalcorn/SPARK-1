# SPDX-License-Identifier: MIT
"""S44 geometry and repeatable intersection records in mm. No hardware release."""
import io,csv,hashlib,zipfile,sys,math,json
from pathlib import Path
from functools import lru_cache
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
out=Path('results');out.mkdir(exist_ok=True)
def outcsv(name,rs):
    with (out/(name+'.csv')).open('w')as f:
        w=csv.DictWriter(f,list(rs[0]),lineterminator='\n')
        w.writeheader();w.writerows(rs)
def read(b):return list(csv.DictReader(io.StringIO(b.decode())))
def zipcheck(f,h):
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    return zipfile.ZipFile(f)
l=zipcheck(sys.argv[1],'de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86')
i=zipfile.ZipFile(io.BytesIO(l.read('integration.zip')))
original=dict(zip(i.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(i.read('assembly.brep'))).Solids(),strict=True))
G={r['id']:r['group']for r in read(l.read('paired.csv'))}
assert len(original)==1962 and sum(k in G for k in original)==1247
def b(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def c(x,y,z,d,h,u=(0,0,1)):return cq.Solid.makeCylinder(d*.5,h,(x,y,z),u)
@lru_cache(maxsize=None)
def bb(q):
    a=q.BoundingBox();return a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax
def fmt(v):return ' '.join(f'{i:.5f}' for i in v)
def hits(q,k,scene,key,report,skip=None):
    a=bb(q); bad={}
    for n,v in scene.items():
        if n==k or (skip and n in skip):continue
        t=bb(v)
        if any(t[j]>=a[j+3]-1.e-5 or a[j]>=t[j+3]-1.e-5 for j in range(3)):continue
        t=q.intersect(v)
        w=sum(abs(f.Volume())for f in t.Solids())
        report.append(dict(test=key,moving=k,stationary=n,mm3=round(w,6),hit=int(w>1.e-5),release=0))
        if w>1.e-5:bad[n]=round(w,5)
    return bad
