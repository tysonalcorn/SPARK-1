# SPDX-License-Identifier: MIT
"""Supplemental dimensional audit of the two actual L44 host CAD files in the earlier study. No hardware commands."""
import csv,sys,math,io,hashlib
from pathlib import Path
from zipfile import ZipFile
import cadquery as cq
p=Path(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(p.read_bytes())=="2c432a2bb6c8743cc8093288f2f48ccbd875b653ffa3c380f34c4993e1a80b16"
with ZipFile(p)as Z:
 for name in ['CRL44.zip','UKL44.zip']:
  raw=Z.read(name)
  with ZipFile(io.BytesIO(raw))as z:
   ids=z.read('order.txt').decode().splitlines()
   assert len(ids)==len(set(ids))
   a=dict(zip(ids,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
  print(name,sha(raw),len(a),'occurrences')
  scan=[]
  for k,part in a.items():
   bb=part.BoundingBox()
   ext=[round(float(j),3)for j in (bb.xlen,bb.ylen,bb.zlen)]
   if k in ('S48_housing','S48_output_face','G28_E_gauge','G28_W_gauge','IO14_C1','IO14_D455','C1'):
    print(k,*ext,'mm; center of bounds',*[round(v,2)for v in bb.center.toTuple()])
    assert part.isValid()
   if abs(ext[0]-55.6)<.1 and abs(ext[1]-55.6)<.1 and abs(ext[2]-41.3)<.1:scan.append(k)
  for key,dia in [('S48_housing',90),('G28_E_gauge',80),('G28_W_gauge',52)]:
   q=a[key].BoundingBox()
   assert abs(q.xlen-dia)<.001 and abs(q.zlen-dia)<.001
  print('Identical axis-aligned C1 size',scan)
  assert scan==['IO14_C1']
  print('Names and envelopes only. A matching size does not qualify a joint. Absence of a second exact box is not a complete sensor audit.')
  del a

