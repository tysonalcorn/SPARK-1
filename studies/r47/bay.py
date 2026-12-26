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
I=unpack('integration')
parts={r['id']:r['group'] for r in rows('S43') if r['id'] in I}
assert len(parts)==1247
selected={k:v for k,v in I.items() if k in parts and parts[k] not in ('02-carriers','03-battery')}
print('Raw lower parts',len(parts),'excluding carrier and battery',len(selected))
assert abs(min(box(s)[2]for k,s in I.items()if k not in parts)-788)<.01
q=[]
def exam(label,shape):
    hits=[]
    for k,v in selected.items():
        mm=vol(v,shape)
        if mm>.0001:hits.append((k,mm))
    print(label,len(hits),dict(Counter(parts[k] for k,h in hits)))
    q.extend((label,k,parts[k],x)for k,x in hits)
def boxref(dx,dy,dz,z0):
    return cq.Solid.makeBox(dx,dy,dz,(-dx/2,-dy/2,z0))
for t in (357,365):
    exam('body'+str(t),boxref(465,545,t,0))
    exam('outside'+str(t),boxref(1040,1040,47,t-47).cut(boxref(465,545,49,t-48)))
for name,l,w,h,c in [('N60',313,247,148,460),('N40',300,171,144,460),('B60',300,175,150,460),('B60reference',300,175,150,502)]:
    for pad in ([3] if name=='B60reference' else [0,5] if name=='B60' else [0]):
        for dx in ([0,500] if name.startswith('B60') else [0]):
            env=cq.Solid.makeBox(l+2*pad+dx,w+2*pad,h+2*pad,(-l/2-pad,-w/2-pad,c-h/2-pad))
            exam(name+'+'+str(pad)+'_X'+str(dx),env)
report('bayhits','test lower_part group overlap_mm3',q)
print('Bounding gauges through retained stationary parts only, no supports, controls, leads or cover motion.')
