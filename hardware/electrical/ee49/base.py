import cadquery as cq, csv, zipfile, io, math, hashlib,sys
from pathlib import Path
cq.Shape._bool_op.__defaults__=(False,)
P=Path(__file__).resolve().parent;I=P/'inputs';O=P/'tables';O.mkdir(exist_ok=True)
def write(k,v):
 with (O/(k+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(v[0])+['release'],lineterminator='\n')
    w.writeheader()
    for r in v:w.writerow({j:round(t,8)if type(t)==float else t for j,t in r.items()}|{'release':0})
def read(path):return list(csv.DictReader(path.open()))
def bb(v):
 a=v.BoundingBox();return [a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax]
def raw(t):return ' '.join(f'{q:.5f}'for q in t)
def near(a,b):return min(min(a[i+3],b[i+3])-max(a[i],b[i])for i in range(3))>1e-5
def box(a):return cq.Solid.makeBox(*(a[i+3]-a[i] for i in range(3)),a[:3])
ctx=Path(sys.argv[1])
assert hashlib.sha256(ctx.read_bytes()).hexdigest()=='8bba34aa3f087546f652380bbeb8150a5a576802bd7cdcd28dd667887110ac55'
z=zipfile.ZipFile(ctx)
def rows(n):return list(csv.DictReader(io.StringIO(z.read(n+'.csv').decode())))
def scene(n):
 t=cq.Shape.importBrep(io.BytesIO(z.read(n+'.brep'))).Solids();r=rows(n)
 assert len(t)==len(r)
 for s,q in zip(t,r):
    assert max(abs(a-b)for a,b in zip(bb(s),map(float,q['bounds'].split())))<.001,q
 return dict(zip([q['id']for q in r],t))
