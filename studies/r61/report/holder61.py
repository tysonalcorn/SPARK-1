"""Optional R61 check on original S56 native studies only. Geometric witnesses, no dynamic or retention credit."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import io,sys,csv
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
p=Path(sys.argv[1])
def load(tag):
    raw=(p/(tag+'.zip')).read_bytes()
    with ZipFile(io.BytesIO(raw))as z:
        names=z.read('order.txt').decode().splitlines()
        s=dict(zip(names,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
    print(tag,sha256(raw).hexdigest(),len(s))
    return s
def common(a,b):return sum(z.Volume()for z in a.intersect(b).Solids())
def box(q):
    b=q.BoundingBox()
    return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def maybe(a,b):
    return all(a[i+3]>b[i]+.00001 and b[i+3]>a[i]+.00001 for i in range(3))
x=load('X100M')
for r in csv.DictReader((p/'bridge_hits.csv').open()):
    v=common(x[r['gauge']],x[r['obstacle']])
    assert abs(v-float(r['mm3']))<.01
    print('bridge',r['test'],r['gauge'],r['obstacle'],round(v,5))
s=load('D200')
bb={n:box(i)for n,i in s.items()}
drive=load('takeoff')
for n,t in drive.items():
    for k,b in bb.items():
        if k in [n[:3]+'takeoff',n[:3]+'axle']or not maybe(box(t),b):continue
        v=common(t,s[k])
        if v>.001:print('drive',n,k,round(v,3))
for key in ('LF','RF','LB','RB'):
    lip=s[key+'_lip']
    tread=s[key+'_wheel']
    axle=s[key+'_axle']
    print(key,'axial seam and shaft extension',round(tread.distance(lip),4),round(max(map(abs,box(axle)[1::3]))-max(map(abs,box(lip)[1::3])),4))
    sy=1 if key[0]=='L'else -1
    x=166 if key[1]=='F' else -166
    # A translational sweep of the complete annulus, not just its end positions
    def ext(r):return cq.Solid.makeCylinder(r,8.1,(x,243*sy,100),(0,sy,0))
    band=ext(19).cut(ext(12.5))
    match=common(lip,band)
    assert abs(match-lip.Volume())<.0001
    ob=[n for n,t in s.items()if n!=key+'_lip' and maybe(box(band),bb[n]) and common(band,t)>.001]
    print(key,'continuous 4.1 mm outward translation of annular lip intersecting',ob)
    assert not ob
    for mm in (1,4.1):
        v=lip.translate((0,sy*mm,0))
        clashes=[n for n,t in s.items()if n!=key+'_lip' and maybe(box(v),bb[n]) and common(v,t)>.001]
        print(key,'lip outward',mm,'shaft gap, conflicts',round(v.distance(axle),4),clashes)
floor=s['D_floor']
for j in (0,2,2.05,4):
    v=s['LF_wheel'].translate((0,0,j))
    print('LF rise',j,'D_floor gap, overlap',round(v.distance(floor),5),round(common(v,floor),5))

