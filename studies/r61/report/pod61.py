"""Optional CadQuery. Intersect wheel cylinders with G57BE retained pod panels only."""
from pathlib import Path
import zipfile,hashlib,sys,io,csv
import cadquery as cq
p=Path(sys.argv[1])
cq.Shape._bool_op.__defaults__=(False,)
raw=(p/'basis/G57BE.zip').read_bytes()
with zipfile.ZipFile(io.BytesIO(raw)) as f:
    a=dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
pod={k:v for k,v in a.items()if k.startswith(('W9_','P9_'))}
print(hashlib.sha256(raw).hexdigest(),len(a),'solids including',len(pod),'pod parts')
def separated(g,h):
    b,c=g.BoundingBox(),h.BoundingBox()
    return any(getattr(i,m+'min')>getattr(j,m+'max')+10 for m in 'xyz'for i,j in [(b,c),(c,b)])
def contact(row):
    key=row['key']
    u,r,w,y=[float(row[k])for k in ('angle','inflation','width','center')]
    t=cq.Solid.makeCylinder(75+r,w+2*r,(176 if key[1]=='F'else -198,(y if key[0]=='L'else -y)-w/2-r,75),(0,1,0))
    t=t.rotate((-45,0,47),(-45,1,47),u)
    ds=sorted((t.distance(v),k)for k,v in pod.items()if not separated(t,v))
    return ds[0]
r=list(csv.DictReader((p/'results/bridge_envelope.csv').open()))
for b in ('0','1.5','2.5'):
    e=[v for v in r if v['inflation']==b and v['center']=='231' and v['width']=='50']
    vals=[]
    for row in e:
        d,k=contact(row)
        assert abs(float(row['min_gap'])-d)<1e-5
        vals.append((round(d,6),k,row['key'],row['angle']))
    print('inflation',b,'tested',len(e),'worst',min(vals))
for d in [165,200]:
    p0=cq.Solid.makeCylinder(d/2,50,(-198,206,d/2),(0,1,0))
    hits=[]
    for k,v in pod.items():
        if separated(p0,v):continue
        vol=sum(q.Volume()for q in p0.intersect(v).Solids())
        if vol>.0001:hits.append((k,round(vol,4)))
    print('rear left 50 mm wide tire at ground contact and Y231',d,hits)

