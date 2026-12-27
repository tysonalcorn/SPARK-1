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
s=load('X100M27')
bb={k:box(q) for k,q in s.items()}
for r in csv.DictReader((p/'raised_hits.csv').open()):
    v=common(s[r['gauge']],s[r['obstacle']])
    assert abs(v-float(r['mm3']))<.01
    print('raised',r['test'],r['gauge'],r['obstacle'],round(v,5))
for k in ['X100M_box','bridge','arm0','arm1','flange0','flange1','U_foam','U_floor','C30_post_L1','C30_post_R0']:
    print(k,'bounds',*[round(a,3)for a in bb[k]],'volume mm3',round(s[k].Volume(),3))
for k in ['arm0','arm1','bridge','flange0','flange1','X100M_box']:
    touching=[n for n,b in bb.items() if n!=k and maybe([v+(-.02 if i<3 else .02) for i,v in enumerate(bb[k])],b) and s[k].distance(s[n])<.01]
    print(k,'contact or collision within .01 mm',*touching)
for k in ['arm0','arm1']:
    a=s[k]; q=s['U_floor']
    last=common(a.translate((0,0,.01)),q)/.01
    print(k,'support overlap proxy 10 micron up mm2',round(last,3))
    print(k,'distance from base',round(a.distance(s['X100M_box']),4),'under support region Y=-151…-235')
print('plate area, outer box area at fixed nominal thickness',round(s['bridge'].Volume()/6,3),252*302)
for key in ['C30_post_L0','C30_post_L1','C30_post_R0','C30_post_R1']:
    a=s[key]
    print(key,'footprint 0.01 overlap mm2',round(common(a.translate((0,0,-.01)),s['bridge'])/.01,3),'of bottom',round(common(a,cq.Solid.makeBox(300,300,.01,(-150,-150,239)))/.01,3))

