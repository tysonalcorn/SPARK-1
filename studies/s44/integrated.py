# SPDX-License-Identifier: MIT
"""Check exact L22 integrated geometry including wire gauges independently from studio finishes."""
import csv,hashlib,zipfile,io,sys
from pathlib import Path
import cadquery as cq
p=Path('results')
def read(f):return list(csv.DictReader(f.open()))
def unpack(f):
    z=zipfile.ZipFile(f)
    return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
target=p/'joint.zip'
assert hashlib.sha256(target.read_bytes()).hexdigest()=='51586dd4a6c9ff4ef7bf4905e25c723570558620aad062d41e1372ea74f0b2b0'
D=unpack(target)
assert len(D)==1964
masks=read(p/'L22-visibility.csv')
vis={r['root']for r in masks}
dropped=set(D)-vis
assert len(dropped)==9
z=zipfile.ZipFile(sys.argv[1])
extra=z.read('rotary.txt').decode().splitlines()
assert vis-set(D)==set(extra)
s=io.BytesIO(z.read('rotary.brep'))
leads=dict(zip(extra,cq.Shape.importBrep(s).Solids(),strict=True))
assert len(leads)==16
with zipfile.ZipFile(p/'L22-reserves.zip','w',zipfile.ZIP_DEFLATED)as w:
    for fn in ['rotary.txt','rotary.brep','colour-split.csv','centres.csv']:w.writestr(fn,z.read(fn))
common={r['id']:r for r in read(p/'S44-body-index.csv')}
new={r['id']for r in read(p/'added.csv')}
scene=D|leads
def bounds(v):
    a=v.BoundingBox()
    return (a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax)
bx={k:bounds(q)for k,q in scene.items()}
data=[];court=[];pairs=[]
cq.Shape._bool_op.__defaults__=(False,)
for k,q in scene.items():
    dims=bx[k];V=q.Volume()
    ok=q.isValid()
    assert ok
    owner='lead' if k in leads else ('changed' if k in new else ('original' if k in common and common[k]['owner']!='L21' else 'L22'))
    if owner in ('original','changed'):
        assert abs(float(common[k]['mm3'])-V)<.1,k
        assert max(abs(i-j)for i,j in zip(map(float,common[k]['bounds'].split()),dims))<.002,k
    a=[h for h in masks if h['root']==k]
    data.append(dict(id=k,group=owner,analysis=int(k in dropped),regions=len(a),cover=int(any(h['removable']=='1'for h in a)),volume=round(V,6),bounds=' '.join(f'{v:.5f}'for v in dims),release=0))
    if k in new:
        for other,box in bx.items():
            if other in new and other>=k:continue
            if any(dims[j]>=box[j+3]-1e-5 or dims[j+3]<=box[j]+1e-5 for j in range(3)):continue
            vol=sum(abs(v.Volume())for v in q.intersect(scene[other]).Solids())
            pairs.append(dict(id=k,other=other,mm3=round(vol,6),hit=int(vol>1e-5),release=0))
    x,y,zl,X,Y,Z=dims
    if k in new or k.startswith(('N9_fixed','H9_GL_guard','H9_GV_opal','H9_IR_lens'))or (k[0].isdigit()and (int(k.split('-')[0])in (1702,1703,1704,1705,1706,1711,1830,1835,1453) or 'R9_'in k or 'W9_'in k)):
        court.append(dict(id=k,x=x,X=X,y=y,Y=Y,z=zl,Z=Z,service='held',release=0))
for name,records in [('index',data),('clashes',pairs),('interfaces',court)]:
    with (p/('L22-'+name+'.csv')).open('w')as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
print('comparable',sum(x['group'] in ['original','changed']for x in data));print(len(D),len(extra),len(set(common)&set(D)),len(dropped),len(pairs),sum(r['hit']for r in pairs),flush=True)
