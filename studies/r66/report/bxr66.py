# SPDX-License-Identifier: MIT
"""S61-C read-only witness, CadQuery 2.7. Input is studies/s61/out/corner.zip.
Original geometric gauge, not supplier geometry. Literal dimension interpretation.
"""
from zipfile import ZipFile
from io import BytesIO
import cadquery as cq
import sys,hashlib
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()=='7dd7b6b829d3878af9536b83802f6960e890c6b8dffc1c6c2be922cfd4a38ed8'
print('corner sha256',hashlib.sha256(b).hexdigest())
with ZipFile(BytesIO(b))as z:
 a=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
print('CAD parts',len(a))
def measure(u,v):
 return sum(abs(x.Volume())for x in u.intersect(v).Solids())
def bounds(s):
 v=s.BoundingBox()
 return -v.ymax,-v.ymin
def tube(r,lo,hi):
 return cq.Solid.makeCylinder(r,hi-lo,(176,-lo,75),(0,-1,0))
def keyhub(lo):
 # Size 06. 20 nominal hub bore with generous 6.2 rectangular key relief to 12.6 radius.
 hi=lo+12.5
 gap=cq.Solid.makeBox(6.2,hi-lo+2,13,(172.9,-hi-1,74.6))
 return tube(18,lo,hi).cut(tube(10,lo-1,hi+1),gap)
brake,clip,dog=[a['RF_'+k]for k in ('brake','groove','dog')]
print('clip vs frozen brake mm3',round(measure(brake,clip),5))
face=bounds(brake)[1]
print('outward distances brake face, clip ends, dog outer',*(round(k,3)for k in (face,*bounds(clip),bounds(dog)[1])))
for k,depth in [('A',25.),('B',30.5)]:
 t=keyhub(face-depth)
 print('hub setting',k,'span',*(round(v,3)for v in bounds(t)))
 for j in ('groove','dog','drive0','brakeKey','shim'):
  q=measure(t,a['RF_'+j]);print(j,round(q,3),'mm3')
  if j=='groove':assert q>100
  if j=='dog'and k=='B':assert q>100
assert measure(brake,clip)<1e-5

