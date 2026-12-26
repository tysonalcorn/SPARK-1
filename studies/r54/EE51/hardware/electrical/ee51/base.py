import csv, zipfile, io, math, hashlib,sys
from pathlib import Path
if Path(sys.argv[0]).stem in ['fit','spaces','bay','guides','checkCAD']:
 import cadquery as cq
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
assert hashlib.sha256(ctx.read_bytes()).hexdigest()=='54e152c509a29d134ccde737baacc1a787c4ee90e0e38196cccd1d4506422bc9'
z=zipfile.ZipFile(ctx)
def rows(n):return list(csv.DictReader(io.StringIO(z.read(n+'.csv').decode())))

def scene(n):
 return dict(zip([r['id']for r in rows(n)],cq.Shape.importBrep(io.BytesIO(z.read(n+'.brep'))).Solids(),strict=True))
def edges(n):return {r['id']:list(map(float,r['bounds'].split()))if 'bounds'in r else [float(r[k])for k in 'x0 y0 z0 x1 y1 z1'.split()]for r in rows(n)}
def step(k):
 import tempfile
 with tempfile.TemporaryDirectory()as d:
    f=Path(d)/(k+'.step');f.write_bytes(z.read(f.name));p=cq.importers.importStep(str(f)).val().Solids()
    for s,row in zip(p,rows(k),strict=True):assert abs(s.Volume()-float(row.get('vol')or row['volume']))<.05
    return dict(zip([q['id']for q in rows(k)],p,strict=True))
def save(k,d):
 t=cq.Compound.makeCompound(list(d.values()));t.exportStep(str(P/(k+'.step')))
 write(k,[dict(id=a,volume=s.Volume(),bounds=raw(bb(s)))for a,s in d.items()])
