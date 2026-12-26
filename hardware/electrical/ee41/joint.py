from pathlib import Path
import sys,csv,hashlib,io,zipfile,cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
root,g,geo,out=map(Path,sys.argv[1:])
def verify(p,h):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    return p
idx=list(csv.DictReader(verify(root/'tower.csv','fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430').open()))
with zipfile.ZipFile(verify(root/'tower.zip','defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329'))as z:
    tower=dict(zip([r['id']for r in idx],cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert len(tower)==348
B={r['id']:list(map(float,r['bounds'].split()))for r in idx}
idx2=list(csv.DictReader(verify(g/'Cradle.csv','9a65e212fd09bdefeb3967a533113ec61de9e4452c7c60a22633ad35911aa1cd').open()))
with zipfile.ZipFile(verify(g/'Cradle.zip','4002ec7b09bd00bfc012a7f04bbad13ea0e1030a37e2f8fd4da5076ade97e687'))as z:
    add=dict(zip([r['id']for r in idx2],cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert set(tower)&set(add)=={'T_interface'}
tower.update(add)
B.update({r['id']:list(map(float,r['bounds'].split()))for r in idx2})
assert len(tower)==443
out.mkdir(exist_ok=True)
T=[]
for file in ('station','tools'):
    geom=cq.Shape.importBrep(str(geo/(file+'.brep'))).Solids()
    for s,r in zip(geom,csv.DictReader((geo/(file+'.csv')).open()),strict=True):
        k=r['part']
        if k in ('positive','negative','glove','bad_square'):continue
        b=s.BoundingBox();a=(b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
        hits=[];gap=2.0
        for n,t in tower.items():
            v=B[n]
            if any(a[i]>=v[i+3]+2 or v[i]>=a[i+3]+2 for i in range(3)):continue
            g=s.distance(t);gap=min(g,gap)
            if g<1e-6 and sum(abs(p.Volume())for p in s.intersect(t).Solids())>1e-6:hits.append(n)
        T.append([file,k,len(hits),' '.join(hits),round(gap,5),0])
for r in csv.DictReader((geo/'route.csv').open()):
    A,M,Z=[cq.Vector(*(float(r[x+q])for x in 'xyz'))for q in ('0','m','1')]
    e=cq.Edge.makeLine(A,Z)if r['type']=='LINE'else cq.Edge.makeThreePointArc(A,M,Z)
    w=cq.Wire.assembleEdges([e])
    s=cq.Workplane(cq.Plane(A,normal=e.tangentAt(0))).circle(4.1).sweep(w).val()
    hits=[];gap=2.0
    b=s.BoundingBox();a=(b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
    for n,t in tower.items():
        v=B[n]
        if any(a[i]>=v[i+3]+2 or v[i]>=a[i+3]+2 for i in range(3)):continue
        f=s.distance(t);gap=min(gap,f)
        if f<1e-6 and sum(abs(p.Volume())for p in s.intersect(t).Solids())>1e-6:hits.append(n)
    T.append(['forbidden_live_route',r['segment'],len(hits),' '.join(hits),round(gap,5),0])
with (out/'combined.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('set gauge hits names gap_capped2 release'.split());w.writerows(T)
print([q[:4]for q in T if q[2]])
