# SPDX-License-Identifier: MIT
"""Optional CAD replay against the pinned parked archive. No hardware interaction."""
from pathlib import Path
import csv, hashlib, sys
import cadquery as cq
root=Path(__file__).resolve().parent
f=Path(sys.argv[1])
assert hashlib.sha256(f.read_bytes()).hexdigest()=='b256421ee447e7d8fe3370e90e22e883152044ed7fb678e312b969141dd7d863'
t=root/'input'/'G47-parked.csv'
assert hashlib.sha256(t.read_bytes()).hexdigest()=='6a7106fb53a35138f0be3e227b90d1bf8c75debdb027517aa1ae9f95f6b4ec8e'
comp=cq.Shape.importBrep(str(f))
order=list(csv.DictReader(t.open()))
seen=set()
rows=[]
for i,(s,r) in enumerate(zip(comp.Solids(),order,strict=True),1):
    p=s.BoundingBox()
    err=max(abs(v-w) for v,w in zip([p.xmin,p.ymin,p.zmin,p.xmax,p.ymax,p.zmax],map(float,r['bounds'].split()),strict=True))
    assert err<=0.000051 and r['id'] not in seen,(r,err)
    seen.add(r['id'])
    c=s.Center()
    rows.append([i,r['id'],*[round(a,8) for a in (s.Volume(),c.x,c.y,c.z,err)],0])
print(len(rows),'solids, max absolute extent residual mm',max(r[-2] for r in rows))
with (root/'input'/'G47-readback.csv').open('w',newline='') as o:
    w=csv.writer(o,lineterminator='\n')
    w.writerow(('pos','id','mm3','x','y','z','max_difference_mm','release'));w.writerows(rows)
