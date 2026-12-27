# SPDX-License-Identifier: MIT
"""Optional cross-study geometric replay on the terminal S63-P. No hardware interfaces."""
from pathlib import Path
import csv,io,sys,tempfile,hashlib
from zipfile import ZipFile
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def reader(i,check):
    b=Path(sys.argv[i]).read_bytes()
    assert hashlib.sha256(b).hexdigest()==check
    return ZipFile(io.BytesIO(b))
with reader(1,'9cd314666977697e29b8e8c322ff27178547c56aa33dcb7f0cfe6f83e1aa8307')as z:
    with ZipFile(io.BytesIO(z.read('studies/s63/out/S63-P.zip')))as inner:
        keys=inner.read('order.txt').decode().splitlines()
        real=dict(zip(keys,cq.Shape.importBrep(io.BytesIO(inner.read('assembly.brep'))).Solids(),strict=True))
with reader(2,'f2251992230b8fb5c5ce4f36c1487ed61cd837287249bf69457e96f19405b890') as z,tempfile.TemporaryDirectory()as d:
    p=Path(d)/'travel0.step'
    p.write_bytes(z.read('hardware/electrical/ee68/travel0.step'))
    items=list(csv.DictReader(io.StringIO(z.read('hardware/electrical/ee68/tables/travel0.csv').decode())))
    f=cq.importers.importStep(str(p)).val().Solids()
def bounds(s):
    b=s.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def overlap(a,b):return min(min(a[j+3],b[j+3])-max(a[j],b[j]) for j in range(3))>1e-5
part={}
for r,s in zip(items,f,strict=True):
    assert abs(float(r['volume'])-s.Volume())<.01 and s.isValid()
    assert max(abs(x-y)for x,y in zip(bounds(s),map(float,r['bound'].split())))<.005
    part[r['id']]=s
assert len(real)==2351 and len(part)==86
remove={'D58_base','D58_pack','strap0','strap1'}
for k in remove:
    assert max(abs(x-y)for x,y in zip(bounds(real[k]),bounds(part[k].translate((0,0,-5)))))<.01
print('S63-P',len(real),'EE68 transferred STEP labels, volumes and bounds',len(part))
shell={k:bounds(s)for k,s in real.items() if k not in remove}
print('Removed inherited pan package',len(remove),'stationary underside clips retained when seated',sum(k.startswith('Pclip') for k in shell))
for state,dx,dz in [('seat',0,-5),('lift',0,0),('early',-50,0),('mid',-250,0),('end',-500,0)]:
    count=0
    hits=[]
    for k,s in part.items():
        x=dx if k.startswith(('D58_','strap','keeper','collar','joint','screw')) else 0
        u=s.translate((x,0,dz))
        a=bounds(u)
        for n,b in shell.items():
            if (state!='seat'and n.startswith('Pclip'))or not overlap(a,b):continue
            count+=1
            w=sum(abs(t.Volume())for t in u.intersect(real[n]).Solids())
            if w>.001:hits.append((k,n,round(w,4)))
    print(state,'broad-phase pairs, positive host overlaps >0.001 mm3, first hits',count,len(hits),hits[:8])
print('Fixture positions only. No internal fixture, driver, foundation, cable path, restraint or operating clearance inferred.')

