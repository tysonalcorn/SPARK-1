# SPDX-License-Identifier: MIT
"""Exact inputs for the G45 comparison. Read local archives without extracting vendor files."""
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
    'EE45':('SPARK-1-EE45-review.zip','535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073'),
    'G44':('SPARK-1-G44-frozen.zip','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a'),
    'S44':('SPARK-1-S44-review.zip','5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6'),
    'G43':('SPARK-1-G43-frozen.zip','ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd'),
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
def body():
    v=models(package('S44').read('studies/s44/results/joint.zip'))
    assert len(v)==1964
    return v
def keep(v):
    return {k:q for k,q in v.items()if not k.startswith(('G25_', 'G30_', 'K29_'))}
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

groups={r['part']:int(r['link'])for r in g('joint_parts','G43')}
def upgrade(v):
    for k in list(v):
        if k.startswith(('G28_E_', 'G23_palm','H27_finger')):del v[k]
        if k.startswith(('bezel_arm_','bezel_bar','trim_forearm')):groups[k]=1
    q=load44('elbow')
    for k in q:
        if k.startswith('G28_E_'):groups[k]=0 if '_out'in k else 1
    v.update(q)
    for k,t in load44('cowl_palm').items():
        groups[k]=1 if k.startswith('cuff') else 2
        v[k]=t
    for k,t in load44('cheek').items():
        groups[k]=2;v[k]=move(t,0,W,-76)
    v['top_handle']=load44('dock_0')['T']
    return v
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
if __name__=='__main__':
    v=body()
    rows=[dict(id=k,bounds=ext(t),vol=t.Volume())for k,t in v.items()]
    assert len(keep(v))==1896
    save('s44',rows)
    print('arm',len(upgrade(keep(v))))

def ee(k):
    return read(package('EE45').read('hardware/electrical/ee45/results/'+k+'.csv'))
def loop():
    local=home/'input'
    a=(local/'loop.txt').read_bytes()
    b=(local/'loop.brep').read_bytes()
    assert sha256(a).hexdigest()=='607d93af66df7a68d523736139fdd4438a80bbe823dbe833ed117e405deab4cb'
    assert sha256(b).hexdigest()=='e3366dfb98e10a0fcd77d5724fe1cabe74c491f7f5d024af3512b439c7ad7885'
    return dict(zip(a.decode().splitlines(),cq.Shape.importBrep(io.BytesIO(b)).Solids(),strict=True))

def panels():
    buf=(home/'input'/'panel.zip').read_bytes()
    assert sha256(buf).hexdigest()=='c60c5bc064df2b38bb6fde011c441123037f7822c6dd3f6c88c4e0627faec7a4'
    return models(buf)
def shell(m):
    p=panels()
    assert set(p)<=set(m),set(p)-set(m)
    return m|p
def place(m,a,gap=42):
    z={k:transform(k,t,a)for k,t in m.items()}
    for k,d in [('hi',1),('lo',-1)]:
        p=complex(0,(gap-42)/2*d)*ph(a[2])
        z[k]=z[k].translate((p.real,0,p.imag))
    return z
