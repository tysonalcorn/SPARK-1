# SPDX-License-Identifier: MIT
"""Optional volume and centroid replay. Use S43 paired-body.zip and paired-index.csv as arguments."""
from pathlib import Path
import csv,sys,hashlib,zipfile,io
import cadquery as cq
here=Path(__file__).resolve().parent
source,idx=map(Path,sys.argv[1:])
assert hashlib.sha256(idx.read_bytes()).hexdigest()=='0cdd7fc6825358ac74d977fb6d2868aeee51d88ddd90f0544cf41d690f509fd4'
with zipfile.ZipFile(source)as z:
    data=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    names=z.read('order.txt').decode().splitlines()
with (here/'centers44.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['id','cad_x','cad_y','cad_z','volume_mm3'])
    for k,s,r in zip(names,data,csv.DictReader(idx.open()),strict=True):
        assert k==r['id']
        if not k[0].isdigit(): continue
        vol=s.Volume()
        assert abs(vol-float(r['mm3']))<.01
        bb=s.BoundingBox()
        assert max(abs(a-b)for a,b in zip((bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax),map(float,r['bounds'].split())))<.006
        w.writerow([k,*[round(p,5) for p in s.Center().toTuple()],round(vol,5)])
