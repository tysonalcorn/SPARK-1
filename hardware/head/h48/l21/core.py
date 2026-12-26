"""L19 replay. All lengths in millimetres, orientations follow the S40 archive."""
from pathlib import Path
from itertools import combinations,product
import io,csv,sys,zipfile,hashlib,math
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,rows):
    with open(name+'.csv','w')as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
from functools import lru_cache
@lru_cache(None)
def bb(q):
    b=q.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def overlap(a,b):return all(min(a[j+3],b[j+3])-max(a[j],b[j])>1.e-5 for j in range(3))
def box(x,X,y,Y,z,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cz(x,y,z,Z,r):return cq.Solid.makeCylinder(r,Z-z,(x,y,z))
def cx(x,X,y,z,r):return cq.Solid.makeCylinder(r,X-x,(x,y,z),(1,0,0))
def sym(a,x,X):return sorted([a*x,a*X])
def vol(q):return sum(abs(s.Volume())for s in q.Solids())
def hexagon(x,y,z,h,AF):return cq.Workplane('XY').polygon(6,AF/math.cos(math.pi/6)).extrude(h).val().translate((x,y,z))
def cap(x,y,z,r,h,L,af,R):
    return cz(x,y,z-L,z,r).fuse(cz(x,y,z,z+h,R)).cut(hexagon(x,y,z+h*.4,h,af))
def flat(x,y,z,L):
    return cq.Solid.makeCone(2,4.48,2.48,(x,y,z-2.48)).fuse(cz(x,y,z-L,z-2.48,2)).cut(hexagon(x,y,z-1.8,2,2.5))
def cutseat(x,y,z):return cz(x,y,z-10,z+1,2.15).fuse(cq.Solid.makeCone(1.5,5.5,4,(x,y,z-3.2)))
def save_cad(name,D):
    q=cq.Compound.makeCompound(list(D.values()))
    q.exportBrep(name+'.brep');q.exportStep(name+'.step')
    Path(name+'.txt').write_text(''.join(k+'\n' for k in D))
def export(name,D):
    buf=io.BytesIO()
    cq.Compound.makeCompound(list(D.values())).exportBrep(buf)
    with zipfile.ZipFile(name+'.zip','w',compression=zipfile.ZIP_DEFLATED)as z:
        z.writestr('order.txt','\n'.join(D)+'\n')
        z.writestr('assembly.brep',buf.getvalue())
from core import *
import numpy as np
def ring(ri,ro,z,Z):return cz(0,0,z,Z,ro).cut(cz(0,0,z-1,Z+1,ri))
def bore(q,x,y,z,Z,r):return q.cut(cz(x,y,z,Z,r))
def station(r,n=8,phase=0):
    for i in range(n):
        a=math.radians(360*i/n+phase);yield r*math.cos(a),r*math.sin(a)
def drill(q,r,z,Z,R,n=8,phase=0):
    for x,y in station(r,n,phase):q=bore(q,x,y,z,Z,R)
    return q
def brief(q):return ' '.join('%.2f'%v for v in bb(q))
def unpack(name):
    with zipfile.ZipFile(name+'.zip')as z:return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
