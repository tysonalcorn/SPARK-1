"""S39 upright mock-up and service study. Original review geometry, dimensions in mm. Run from this directory."""
import sys, csv, io, zipfile, hashlib, json, tempfile
from pathlib import Path
from itertools import combinations, product
import numpy as np
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
D=Path('results')
D.mkdir(exist_ok=True)
def read(f):
    with open(f) as s:return list(csv.DictReader(s))
def save(f,rows):
    with open(D/(f+'.csv'),'w') as s:
        w=csv.DictWriter(s,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def data(z,n):return cq.Shape.importBrep(io.BytesIO(zipfile.ZipFile(z).read(n+'.brep'))).Solids()
def readin(f,z,n='assembly'):
    rows=read(f)
    q=data(z,n)
    assert len(q)==len(rows)
    for x,r in zip(q,rows):
        assert np.max(np.abs(np.array(list(map(float,r['bounds'].split())))-bounds(x)))<0.006,r
    assert len(set(r['id'] for r in rows))==len(q)
    return {r['id']:x for r,x in zip(rows,q)}
def bounds(a):
    b=a.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def txt(t):return ' '.join(f'{n:.5f}' for n in t)
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cyl(x,y,z,Z,d):return cq.Solid.makeCylinder(d/2,Z-z,(x,y,z))
def cone(x,y,z,Z,d,D):return cq.Solid.makeCone(d/2,D/2,Z-z,(x,y,z))
def yz(x,X,sec):return cq.Workplane('YZ',origin=(x,0,0)).polyline(sec).close().extrude(X-x).val()
def writezip(q,file):
    a=cq.Compound.makeCompound(list(q.values()))
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(D/(file+'.zip'),'w') as zz:
        for ext in ['step','brep']:
            p=Path(tmp)/('assembly.'+ext)
            if ext=='brep':a.exportBrep(str(p))
            else:a.exportStep(str(p))
            zz.writestr(zipfile.ZipInfo(p.name,(2026,1,1,0,0,0)),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)

from functools import lru_cache
@lru_cache(None)
def bb(v):return bounds(v)
def name(k):return k.startswith(('S9_cap','T9_L1_leaf_'))or k=='apron38'
def rod(a,u,d,L):return cq.Solid.makeCylinder(d/2,L,a,u)
def test(t,stage,k,v,p):
    b=bb(v)
    n=0; hits=[]
    for i,w in p.items():
        e=bb(w)
        if any(b[u]>=e[u+3]-1.e-5 or e[u]>=b[u+3]-1.e-5 for u in range(3)):continue
        n+=1
        q=sum(abs(s.Volume())for s in w.intersect(v).Solids())
        if q>1.e-5:hits.append(f'{i}={q:.5f}')
    t.append(dict(stage=stage,id=k,candidates=len(p),narrow=n,hits=len(hits),objects=' '.join(hits),release=0))
    if hits:print(stage,k,' '.join(hits)[:165],flush=True)

def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(base,cache):
    assert h(base/'Fixed38.zip')=='b18a3c9ff0a009982ceebab67d4fe868433f578750303fe4fd9400860a87c0e5'
    B=readin(base/'combined.csv',base/'Fixed38.zip')
    assert len(B)==2337
    cache.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(cache/'source.zip','w')as a:
        for k,v in B.items():
            if bb(v)[2]>910:continue
            s=io.BytesIO()
            v.exportBrep(s)
            a.writestr(k,s.getvalue(),compress_type=8)
    save('basis',[dict(id=k,bounds=txt(bb(v)),kg_per_density=round(v.Volume()/1e6,8),original_index=j+1) for j,(k,v)in enumerate(B.items())])
def choose(cache,pred=lambda k,r:True):
    with zipfile.ZipFile(D/'seed.zip' if str(cache)=='seed' else cache/'source.zip')as a:
        rows={r['id']:np.array(r['bounds'].split(),float)for r in read(D/'basis.csv')}
        return {k:cq.Shape.importBrep(io.BytesIO(a.read(k))).Solids()[0]for k in a.namelist() if pred(k,rows[k])}
if __name__=='__main__':setup(*map(Path,sys.argv[1:]))
