# SPDX-License-Identifier: MIT
"""Exact inputs for the G44 comparison. Read local archives without extracting vendor files."""
from pathlib import Path
from hashlib import sha256
import sys, csv, io, zipfile, math
from math import cos,sin,atan2,hypot,acos,degrees,radians
from itertools import product
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
home=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else home/'inputs'
out=Path(sys.argv[2]) if len(sys.argv)>2 else home/'results'
PINS={
  "SPARK-1-EE43-review.zip": "ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce",
  "SPARK-1-G43-frozen.zip": "ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd",
  "SPARK-1-L21-review.zip": "de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86",
  "SPARK-1-S43-L21-review.zip": "1311fa285391f181fc99232c5a265f3550c0624326b6b6af9c59c17470f2d44d",
  "panel43.csv": "7667473f83257171a393b60c4e7dd24dd98408efbe13e7ded6877da380bb8405",
  "panel43.zip": "e78e89ecf7a944872850b0a461182d17374bca303d9d14270a534c954571ee99"
}
def get(folder,name):
    b=(Path(folder)/name).read_bytes()
    if sha256(b).hexdigest()!=PINS[name]: raise ValueError(name)
    return b
def read(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def member(folder,short,inner):
    archive=next(a for a in PINS if short in a)
    with zipfile.ZipFile(io.BytesIO(get(folder,archive))) as z:
        return z.read(inner)
def write(out,name,items):
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    rows=list(items)
    assert rows
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(rows[0].keys())+['release'],lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()}|{'release':0})
    print(name,len(rows),flush=True)
def content(k):return get(src,next(p for p in PINS if k in p))
def archive(b):return zipfile.ZipFile(io.BytesIO(b))
def old(k):return read(archive(content('G43')).read('studies/g43/results/'+k+'.csv'))
def save(k,t):write(out,k,t)
def vehicle():
    z=archive(archive(content('L21-review')).read('integration.zip'))
    body=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
    assert len(body)==1962
    m={(k.split('-',1)[1] if k.split('-',1)[0].isdigit()else k):v for k,v in body.items()}
    assert len(m)==1962
    return m
def dims(s):
    b=s.BoundingBox()
    return tuple(getattr(b,n)for n in ['xmin','ymin','zmin','xmax','ymax','zmax'])
def bb(a,b,tol=1e-6):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>tol for i in range(3))
def intersect(s,t):return sum(abs(r.Volume()) for r in s.intersect(t).Solids())
def box(x,y,z,dx,dy,dz):return cq.Solid.makeBox(dx,dy,dz,(x,y,z))
def cy(x,y,z,r,l):return cq.Solid.makeCylinder(r,l,(x,y,z),(0,1,0))
def assembly(k,parts,step=True):
    out.mkdir(parents=True,exist_ok=True)
    shape=cq.Compound.makeCompound(list(parts.values()))
    assert all(b.isValid() for b in parts.values())
    save(k,[dict(id=i,mm3=s.Volume(),bounds=' '.join('%.5f'%v for v in dims(s)),solids=len(s.Solids())) for i,s in parts.items()])
    if step:shape.exportStep(str(out/(k+'.step')))
    shape.exportBrep(str(out/(k+'.brep')))
def axis(P):
    b=dims(P);return complex((b[0]+b[3])*.5,(b[2]+b[5])*.5)
S,E,W=[complex(-12.6,930),complex(-145.7247524,644.5130471),complex(154.6416122,697.4757413)]
def cyl(p,y,r,l):return cy(p.real,y,p.imag,r,l)
def ph(deg):return complex(cos(radians(deg)),sin(radians(deg)))
def move(s,old,new,a):return s.rotate((old.real,0,old.imag),(old.real,-1,old.imag),a).translate(((new-old).real,0,(new-old).imag))
def joints(x,z,p=0,lx=115,lz=0,u=315,f=305,alt=1):
    w=complex(x,z)-complex(lx,lz)*ph(p)
    d=w-S;c=(abs(d)**2-u*u-f*f)/(2*u*f)
    if abs(c)>1.000001:return None
    r=alt*acos(max(-1,min(1,c)))
    a=degrees(atan2(d.imag,d.real)-atan2(f*sin(r),u+f*cos(r)))
    return a,a+degrees(r),p
def pivot(a,u=315,f=305):
    e=S+u*ph(a[0]);return S,e,e+f*ph(a[1])
def transform(k,s,a):
    i=groups.get(k,-1)
    return move(s,[S,E,W][i],pivot(a)[i],a[i]-[-115,10,-76][i]) if i>=0 else s
if (src/'SPARK-1-G43-frozen.zip').exists():groups={r['part']:int(r['link'])for r in old('joint_parts')}
