# SPDX-License-Identifier: MIT
"""G48, narrow twin islands, project-only snapshot. Units mm."""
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


PINS={'G47':('SPARK-1-G47-frozen.zip','b74b5a1e2d95667f8cac7e171d08bb09d81f93a345d957371547123f280e2915'),'S46':('SPARK-1-S46-review.zip','50ab09e16fb7ea07fd7bc5bd7b1c1cf89c346f573ec328816a20307735d68d55'),'G46':('SPARK-1-G46-frozen.zip','58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3'),
'L22':('SPARK-1-L22-review.zip','9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb')}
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

def inp(k):return read((home/'input'/(k+'.csv')).read_bytes())
def old(k):return read(package("G47").read("studies/g47/results/"+k+".csv"))
def prior(k):return dict(zip([r['id']for r in old(k)],cq.Shape.importBrep(io.BytesIO(package("G47").read("studies/g47/results/"+k+".brep"))).Solids(),strict=True))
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


def flip(t,s):return t if s>0 else t.mirror('XZ')
def hexY(x,y,z,af,h):
    return cq.Workplane('XZ',origin=(x,y+h,z)).polygon(6,af/cos(math.pi/6)).extrude(h).val()
def bolt(x,y,z,r,l,H,R,A):
    return cy(x,y-l,z,r,l).fuse(cy(x,y,z,R,H)).cut(hexY(x,y+H*.5,z,A,H))

def export(k,d):
    save(k,[dict(id=a,bounds=ext(t)) for a,t in d.items()])
    cq.Compound.makeCompound(list(d.values())).exportBrep(str(out/(k+'.brep')))

def source(k):return read(package('G47').read('studies/g47/input/'+k+'.csv'))
def changed(k):
    return k.startswith(('D0','U0','Dwing','Uwing','Dlid','Ulid','Dbeam','Ubeam','Dgate','Ugate','AM','DC24','Daft','Dfore','Uaft','Ufore','Dface','Uface','Dtop')) and '_root'not in k
def left(k):return k.startswith('U')
def bounds(k):return {r['id']:list(map(float,r['bounds'].split())) for r in data(k)}
def build():
    v=prior('vehicle')
    r={k:t for k,t in v.items()if changed(k)}
    export('retire',r)
    near={k:v[k] for k,a in [(r['id'],list(map(float,r['bounds'].split()))) for r in old('vehicle')] if k not in r and a[5]>175 and a[2]<488 and max(a[4],-a[1])>=154}
    export('neighbors',near)
    print("prior",len(v),'replace',len(r))
    w=package('S46')
    j=zipfile.ZipFile(io.BytesIO(w.read("studies/s46/split/S46-split.zip")))
    print(j.namelist()[:6])
    print('split',j.read('order.txt')[:80])
if __name__=='__main__':build()
