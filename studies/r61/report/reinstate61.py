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
s=load('M56')
bb={k:box(q)for k,q in s.items()}
x='X100M_box'
v=s[x]
assert list(map(round,bb[x]))==[-239,-235,0,231,235,233]
def find(label,gauge,exclude):
    bounds=box(gauge)
    vals=[(k,round(common(gauge,q),4))for k,q in s.items()if k not in exclude and maybe(bounds,bb[k])]
    hits=[(k,v)for k,v in vals if v>.00001]
    print(label,len(hits),hits[:6])
    return hits
for k in ['arm0','arm1','bridge','flange0','flange1',x]:
    print(k, 'mm', list(map(round,bb[k])), 'volume mm3',round(s[k].Volume(),3))
    assert not find('overlap',s[k],[k])
    print('contacts within 10 microns',*[n for n,b in bb.items()if n!=k and maybe([u+(-.02 if i<3 else .02) for i,u in enumerate(bb[k])],b) and s[k].distance(s[n])<.01])
for key in ['C30_post_L0','C30_post_L1','C30_post_R0','C30_post_R1']:
    a=s[key]
    print(key,'footprint 0.01 overlap mm2',round(common(a.translate((0,0,-.01)),s['bridge'])/.01,3),'of bottom',round(common(a,cq.Solid.makeBox(300,300,.01,(-150,-150,239)))/.01,3))
print('Al assumption kg',round(sum(s[q].Volume()*2.70e-6 for q in ['arm0','arm1','bridge','flange0','flange1']),6))
for dw,dh in [(0,0),(1,0),(1.9,0),(2.1,0),(3.1,0),(0,.1),(0,2),(0,25)]:
    b=cq.Solid.makeBox(470+2*dw,470+2*dw,533+dh,(-239-dw,-235-dw,-300))
    find(('bottom insertion, each side +, top +',dw,dh),b,[x])


seen=set(k for k in s if k.startswith(('U_','U53_','B49_')) and 'lid' not in k)
for y,w,h in [(-250,80,230),(-228,230,80)]:
    for clearance in [0,50]:
        dim=330+2*clearance
        find(('module width, end clearance',w,clearance),cq.Solid.makeBox(dim,w,h,(-16-dim/2,y-w/2,240)),seen)


restored=set(s)-set(load('OEM56'))
assert len(restored)==21
print('restored',len(restored),sorted(restored))
for k in sorted(restored):
    assert not find('restored overlap '+k,s[k],[k])
for k in ('S48_housing','S48_output_face','D_isolator','shield'):
    print(k,'bbox',*[round(x,3)for x in bb[k]])
