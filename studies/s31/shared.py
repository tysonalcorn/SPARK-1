"""SPARK-1 S31. Global mm. No release."""
from pathlib import Path
import os,sys,hashlib,zipfile,io,csv,math
import cadquery as cq
import numpy as np
cq.Shape._bool_op.__defaults__=(False,)
ROOT=Path(__file__).resolve().parents[2]
if not __debug__: raise RuntimeError('Assertions required')
D=Path(os.environ['S31_OUT']).resolve()
D.mkdir(exist_ok=True,parents=True)
B=ROOT/'validation'
def pin(f,s):assert hashlib.sha256(f.read_bytes()).hexdigest()==s,f
checklist={p:h for h,p in (x.split('  ',1)for x in (ROOT/'SHA256SUMS').read_text().splitlines())}
for p in ['cad/assembly.zip','cad/parts.csv','validation/budget.csv','validation/swap.csv','validation/supported.csv']:
    pin(ROOT/p,checklist[p])
def read(p):
    with p.open()as f:return list(csv.DictReader(f))
def out(k,rows):
    with (D/(k+'.csv')).open('w')as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def fmt(a):return ' '.join('%.6f'%x for x in a)
def one(q):
    r,=q.Solids()
    assert r.isValid() and r.Volume()>0
    return r
def bounds(q):
    b=q.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def txtb(r):return np.fromstring(r['bounds'],sep=' ')
def gap(a,b):return max(max(a[:3]-b[3:]),max(b[:3]-a[3:]))
def overlap(a,b):return sum(abs(q.Volume())for q in a.intersect(b).Solids())
def box(x1,x2,y1,y2,z1,z2):return cq.Solid.makeBox(x2-x1,y2-y1,z2-z1,(x1,y1,z1))
def bar(x,z,y1,y2,r):return cq.Solid.makeCylinder(r,y2-y1,(x,y1,z),(0,1,0))
def face(poly,y1,y2):return cq.Workplane('XZ',origin=(0,y2,0)).polyline(poly).close().extrude(y2-y1).val()
def hexagon(x,z,y1,y2,af):return cq.Workplane('XZ',origin=(x,y2,z)).polygon(6,af/math.cos(math.pi/6)).extrude(y2-y1).val()
def orient(q,s):return q if s==1 else q.mirror('XZ')
def side(s,k):return ('D31_L_'if s==1 else 'D31_R_')+k
def readback(f,n,ids):
    with zipfile.ZipFile(f)as z: qs=cq.Shape.importBrep(io.BytesIO(z.read(n+'.brep'))).Solids()
    return dict(zip(ids,qs,strict=True))
ref={r['id']:dict(r,bounds=r['bounds_mm']) for r in read(ROOT/'cad/parts.csv')}
def donor():return readback(ROOT/'cad/assembly.zip','assembly',ref)
def option():return readback(D/'Direct.zip','Direct',[r['id']for r in read(D/'add.csv')])
def omitted(k):
    return k.startswith(('K29_','G30_','C30_post_','C30_barrel_','C30_M8_','C30_washer_','U24_web_'))or k=='C30_crossmember'or(k.startswith('G25_')and k.endswith('_cartridge'))
stations=[(-94,158),(94,158),(-59,124),(43,124)]
casters=[-166,150]
