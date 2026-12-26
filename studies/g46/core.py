# SPDX-License-Identifier: MIT
"""Reconstruct exact EE46 lower, S45 + L24 staged upper and G45 motion datums."""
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
import functools

PINS={
 'G45':('SPARK-1-G45-frozen.zip','da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136'),
 'EE46':('SPARK-1-EE46-review.zip','b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae'),
 'inert':('SPARK-1-EE46-inert.zip','341bc3c9f2fc725691437a7895e01a3f3fffe8486c7d9adf4416324fbd5c22b6'),
 'L24':('joint.zip','20fe0455dd75cb284e41baedf1a28839cec367d2fa4bd091e706a34fb10e3d09'),
 'G44':('SPARK-1-G44-frozen.zip','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a'),
 'L22':('SPARK-1-L22-review.zip','9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb'),
 'L23':('SPARK-1-L23-review.zip','8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39')}
@functools.lru_cache(None)
def package(tag):
    f,d=PINS[tag]
    raw=(src/f).read_bytes()
    assert sha256(raw).hexdigest()==d
    return zipfile.ZipFile(io.BytesIO(raw))
def read(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def data(name):
    return read((out/(name+'.csv')).read_bytes())
def g(k,tag='G44'):
    return read(package(tag).read('studies/'+tag.lower()+'/results/'+k+'.csv'))
def load44(k):
    table=g(k)
    solids=cq.Shape.importBrep(io.BytesIO(package("G44").read('studies/g44/results/'+k+'.brep'))).Solids()
    return dict(zip([r["id"] for r in table],solids,strict=True))
def cleanup(k):
    return k.split("-",1)[1] if k.split("-",1)[0].isdigit() else k
def models(b):
    z=zipfile.ZipFile(io.BytesIO(b))
    a=[cleanup(k) for k in z.read("order.txt").decode().splitlines()]
    assert len(set(a))==len(a)
    return dict(zip(a,cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids(),strict=True))

def ext(s):
    return ' '.join(f'{x:.4f}' for x in dims(s))
def cub(l,r,f,b,h,t):
    return box(l,f,h,r-l,b-f,t-h)
def zc(x,y,z,r,h):
    return cq.Solid.makeCylinder(r,h,(x,y,z))
def xc(x,y,z,r,l):
    return cq.Solid.makeCylinder(r,l,(x,y,z),(1,0,0))
def tool(s,x,y,z):
    return s.translate((x,y,z))
def read_gauge(k):
    return dict(zip([r['id'] for r in data(k)],cq.Shape.importBrep(str(out/(k+'.brep'))).Solids(),strict=True))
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
def save(k,t):write(out,k,t)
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


def compare(label,new,rest,cols,internal=False,clip=1e-5):
    count=0;hits=[]
    bounds={k:dims(t)for k,t in rest.items()}
    objs=dict(rest)
    for k,s in new.items():
        d=dims(s)
        for j,b in bounds.items():
            if j==k or not bb(d,b):continue
            count+=1;mm=intersect(s,objs[j])
            if mm>clip:hits.append(k+'~'+j)
            cols.append(dict(label=label,key=k,other=j,mm3=mm,hit=int(mm>clip)))
        if internal:objs[k]=s;bounds[k]=d
    print(label,count,len(hits),' '.join(hits[:4]),flush=True)
    return hits

def e(k):
    return read(package('EE46').read('hardware/electrical/ee46/tables/'+k+'.csv'))
def sub(k):return g(k,'G45')
def packed(z):
    a=[cleanup(k) for k in z.read("order.txt").decode().splitlines()]
    assert len(set(a))==len(a)
    return dict(zip(a,cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids(),strict=True))
def join():
    d=packed(package('inert'));v=packed(package('L24'))
    assert len(d)==2024 and len(v)==2033
    # Merge by mechanical zone. Match cross-boundary interfaces and list all deltas.
    shared=d.keys()&v.keys()
    updated={k:v[k]for k in v if dims(v[k])[2]>690}
    retired={k:d[k]for k in d if dims(d[k])[2]>690}
    diff=[]
    for k in sorted(shared):
        if k in updated and k in retired:continue
        if abs(d[k].Volume()-v[k].Volume())>.0001 or math.dist(dims(d[k]),dims(v[k]))>.005:diff.append(k)
    print('common',len(shared),'above',len(updated),len(retired),'exceptions',diff)
    print('added',sorted(updated.keys()-retired.keys())[:10],'removed',sorted(retired.keys()-updated.keys())[:10])
    joined={k:q for k,q in d.items() if k not in retired}|updated
    save('zone',[dict(id=k,owner='L24' if k in updated else 'EE46',bounds=ext(t),mm3=t.Volume())for k,t in joined.items()])
    cq.Compound.makeCompound(list(joined.values())).exportBrep(str(out/'zone.brep'))
    print(len(joined))
    p={k:t for k,t in joined.items() if k.startswith(('G28_R','G28_S','G28_U','R9_','V25_prox'))}
    for k in ['G28_R_cup','G28_R_ring','G28_U_channel']:
        t=p[k]
        print(k,[(f.geomType()[:3],ext(f))for f in t.Faces() if f.Area()>1500][:12])
if __name__=='__main__':join()
