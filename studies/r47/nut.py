"""R47 independent OCCT checks. Run from review folder with CadQuery 2.7. No powered testing."""
import io,hashlib,zipfile,csv,math
from pathlib import Path
import cadquery as cq
from functools import lru_cache
from collections import Counter
p=Path('inputs/SPARK-1-L21-review.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
Z=zipfile.ZipFile(p)
def rows(n):return list(csv.DictReader(io.StringIO(Z.read(n+'.csv').decode())))
def unpack(n):
    z=zipfile.ZipFile(io.BytesIO(Z.read(n+'.zip')))
    names=z.read('order.txt').decode().splitlines()
    bodies=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(set(names))==len(names)==len(bodies)
    return dict(zip(names,bodies))
@lru_cache(None)
def box(shape):
    b=shape.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def vol(a,b):
    u,v=box(a),box(b)
    if any(u[i]>=v[i+3]-1e-6 or v[i]>=u[i+3]-1e-6 for i in range(3)):return 0
    return sum(abs(s.Volume())for s in a.intersect(b).Solids())
def axis(x,y,z1,z2,r):
    return cq.Solid.makeCylinder(r,abs(z2-z1),(x,y,min(z1,z2)))
def report(n,header,records):
    with open(n+'.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split()+['release'])
        for r in records:w.writerow(list(r)+[0])

H=unpack('head')
n=H['H9_skin_nut_5_1']
print('nut',box(n),n.Volume(),n.isValid())
for d in (3.499,3.5,3.501):
    t=axis(-52,-125,874.25,999.25,d)
    print('gap',d,n.distance(t),'both ways',vol(t,n),vol(n,t))
    for dz in [987.71,988.9,990.09]:
        s=axis(-52,-125,dz,dz+.001,d)
        print('slice',dz,vol(s,n))
    print('caps witness potential volume bounded by',2.4*(d**2*math.acos(3.28/d)-3.28*math.sqrt(d**2-3.28**2)))
for n in ('spine1','spine-1','base'):
    q=H[n]
    holes=[]
    for f in q.Faces():
        if f.geomType()=='CYLINDER':
            a=f._geomAdaptor().Cylinder()
            v=a.Location().Coord()
            if abs(v[0])>40 and abs(v[1])>91 or n=='base' and abs(v[0])>64:
                holes.append([round(x,3) for x in [*v[:2],a.Radius(),box(f)[2],box(f)[5]]])
    print(n,sorted(holes)[:32])

