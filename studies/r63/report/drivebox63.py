# SPDX-License-Identifier: MIT
"""SD-1000L-24 geometric comparator. Bare case only. No environmental qualification."""
from pathlib import Path
import csv,sys,itertools,io,zipfile,hashlib
import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
p=Path(sys.argv[1])
f=p/'S58-R.zip'
print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
with zipfile.ZipFile(f)as z:
    K=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
with (p/'master.csv').open()as q: M={r['id']:tuple(map(float,(r[k]for k in 'xyzXYZ')))for r in csv.DictReader(q)}
assert set(K)==set(M)
def test(case,x,y,z,L,W,H):
    center=(x,y,z)
    low=(x-L/2,y-W/2,z-H/2);hi=(x+L/2,y+W/2,z+H/2)
    cube=cq.Solid.makeBox(L,W,H,low)
    hits=[]
    for k,b in M.items():
        if all(min(hi[j],b[j+3])-max(low[j],b[j])>1e-6 for j in range(3)) and cube.intersect(K[k]).Volume()>1e-4:
            hits.append(k)
    return (len(hits),x,y,z,hits)
for axis,(L,W) in enumerate([(295,127),(127,295)]):
 for extra in (0,3):
    counts=[]
    for x,y,z in itertools.product((-38,-13.5,12),(-20,0,20),(165,176,190)):
        counts.append(test(axis,x,y,z,L+2*extra,W+2*extra,41+2*extra))
    print(L,W,'radial margin mm',extra,'clear',sum(t[0]==0 for t in counts),'/',len(counts),'fewest',min(counts))
    print('Witness over pack',next(t for t in counts if t[1:4]==(-13.5,0,165)))
print('Box placements only. Unrelocated D2. No mounting, terminal, heat, service or dynamic sweep credit.')

