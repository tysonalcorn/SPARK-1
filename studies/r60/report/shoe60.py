"""Optional R60 S55 BREP check. Read only. Pass the extracted S55 out directory."""
from pathlib import Path
import math,sys,zipfile,io,csv,hashlib
import cadquery as cq
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
path=Path(sys.argv[1])
def rows(f):return list(csv.DictReader((path/(f+'.csv')).open()))
with zipfile.ZipFile(path/'S55.zip')as z:
    keys=z.read('order.txt').decode().splitlines()
    model=TopoDS_Shape()
    BRepTools.Read_s(model,io.BytesIO(z.read('assembly.brep')),BRep_Builder())
    D=dict(zip(keys,cq.Shape.cast(model).Solids(),strict=True))
assert len(D)==len(keys)==len(rows('body'))
print('S55 native bodies',len(D))
def V(k,d,w):
    return D[k].translate(d).intersect(D[w]).Volume()
for side in ('LF','RF','LB','RB'):
    q=side+'_shoe55';s=side+'_saddle55'
    f=side+'_face'
    sign=1 if side[0]=='L'else -1
    print(q,'mm3 nominal, down 0.01, up 0.14, up 0.16, out 0.69, out 0.71',*(round(z,5)for z in [V(q,(0,0,t),s)for t in (0,-.01,.14,.16)]+[V(q,(0,sign*t,0),f)for t in (.69,.71)]))
    assert D[q].isValid()and D[s].isValid()
def transform(k,r):
    y,x,a=[math.degrees(float(r[f]))for f in ('pitch','roll','beam')]
    solid=D[k]
    if k[0]=='L' or k=='B53_arm':
        solid=solid.rotate((-45,0,47),(-45,1,47),-a)
    return solid.rotate((0,0,0),(0,1,0),-y).rotate((0,0,0),(1,0,0),x).translate((0,0,float(r['dz'])))
floor=cq.Solid.makeBox(1200,1200,300,(-600,-600,-300))
for n in ('one','two'):
    row=min((r for r in rows('losses')if r['case']=='shared' and r['class']==n and float(r['crush'])==2),key=lambda r:float(r['metal_mm']))
    k=row['lowest']
    tool=transform(k,row)
    contact=tool.intersect(floor).Volume()
    box=tool.BoundingBox()
    print('shared loss',n,row['missing'],row['dx'],row['dy'],k,'floor gap mm and intersection mm3',round(box.zmin,5),round(contact,5))
    assert box.zmin<0 and contact>0

