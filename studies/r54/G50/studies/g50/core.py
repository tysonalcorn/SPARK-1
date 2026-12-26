# SPDX-License-Identifier: MIT
"""G50, differential drive comparison, project-only snapshot. Units mm."""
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
 "SPARK-1-EE51-review.zip": "7ca518720535aa55e715199ac8947c76560f5f9b27033185816828cd76e74c2b",
 "SPARK-1-EE50-review.zip": "4b819b8dda3bbf68d688b1c825961497392c5273f2e5f3c4bf1ed3bc3178989f",
 "SPARK-1-G49-EE50-fit.zip": "24f284156a0e512c615f38a16474094e7542a084f94879916230138abf2b1923",
 "SPARK-1-G49-frozen.zip": "4e8339e5110943409cd9782df35ac6cb8609a0f221aa66eb45e1a64189af9ecb",
 "SPARK-1-L22-review.zip": "9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb",
 "SPARK-1-S48-review.zip": "5fbff1c381358d9818fd67f7a9887dbd5c5f293126a15332653d334a545392ad",
 "bay_shared.csv": "7de8d9df5f5429ce7dfac5a05cc907798044dae6691a5df681a833033fc9b22c",
 "bay_shared.step": "4b8dfbcb3b3bd32a9a6fa448a422e94f3aedd016845ad47ac7d5a17811adedd5",
 "bay_split.csv": "87954853669406bc9d0ab1e0162c2c13cf03f27a30e6234df7e3ed5adca4ad6d",
 "bay_split.step": "b77e8c1429a7e7c636841a1c2a37cb0ac26b5e046a1f63608da3aed50719e164",
 "installed.csv": "a98f43cc8c836c01eb80931db05fe1f314797ee6796c3224651746848ad40c01",
 "installed.step": "9c831d274465b181a42f6387d8c62924280426feda1dc1ce2e0ebff03e35213f",
 "protected.csv": "8fafd2ef6d91c3fdf16657ffe6e0f77f23bcd1818d7b6e2aa5df8272d9e196c4",
 "protected.step": "59989a8cc950aa301b0c508fd768f785940bb5543e07cfffd80a2d00a544c88a"
}
@functools.lru_cache(None)
def package(tag):
    fn='SPARK-1-'+tag+'.zip'
    data=(src/fn).read_bytes()
    assert sha256(data).hexdigest()==PINS[fn]
    return zipfile.ZipFile(io.BytesIO(data))
def file51(k):
    f=home/'input'/k
    assert sha256(f.read_bytes()).hexdigest()==PINS[k]
    return f
def import51(k):
    t=cq.importers.importStep(str(file51(k+'.step'))).val().Solids()
    rows=read(file51(k+'.csv').read_bytes())
    for i,s in zip(rows,t,strict=True):assert abs(s.Volume()-float(i['volume']))<.01 and s.isValid()
    return dict(zip([r['id']for r in rows],t,strict=True))
def raw(k):return package('G49-EE50-fit').read('studies/g49/results/'+k)
def old(k):return read(raw(k+'.csv'))
def prior(k):return dict(zip([r['id']for r in old(k)],cq.Shape.importBrep(io.BytesIO(raw(k+'.brep'))).Solids(),strict=True))
def old49(k):return read(package('G49-frozen').read('studies/g49/results/'+k+'.csv'))
def read(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def data(name):
    return read((out/(name+'.csv')).read_bytes())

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



def bounds(k):return {r['id']:list(map(float,r['bounds'].split()))for r in data(k)}

if __name__=='__main__':
    ref=prior('overlay')
    assert len(ref)==2309
    low={r['id']:ref[r['id']] for r in old('overlay')if float(r['bounds'].split()[2])<210}
    export('low',low)
    export('aft',{k:t for k,t in low.items() if k.startswith(('LA_','RA_'))})
    for k in ('installed','protected','bay_shared','bay_split'):export('ee_'+k,import51(k))
