# SPDX-License-Identifier: MIT
"""Optional exact-source transfer readback. Tested with CadQuery 2.7.0."""
import sys,hashlib,tempfile,zipfile
from pathlib import Path
import cadquery as cq
file=Path(sys.argv[1])
assert hashlib.sha256(file.read_bytes()).hexdigest()=='3d801400ed9155d78b69b313730f3d36e78d96991d55cbeefa9379aedcd09f21'
with zipfile.ZipFile(file)as z,tempfile.TemporaryDirectory()as d:
 def read(name):
  p=Path(d)/(name+'.step')
  p.write_bytes(z.read('hardware/electrical/ee64/'+p.name))
  return cq.importers.importStep(str(p)).solids().vals()
 group=read('transfer_group');fixture=read('transfer_fixture')
assert len(group)==4 and len(fixture)==7 and all(s.isValid()for s in group+fixture)
beds=[q.translate((0,0,5))for q in fixture if q.BoundingBox().zmax>50]
assert len(beds)==3
unit=cq.Compound.makeCompound(group).translate((0,0,5))
print('EE64 STEP readback. Four moving shapes, three raised 62 mm beds, four approach gauges.')
for angle in (0,-.35,.35,-1,1):
 # A tilt about the envelope center relative to a stationary bed. Physical contact will shift the pivot.
 t=unit.rotate((-13.5,0,108.5),(-13.5,1,108.5),angle)
 for dx in (0,100,250,500):
  q=t.translate((-dx,0,0))
  hit=[round(sum(i.Volume()for i in q.intersect(b).Solids()),2) for b in beds]
  print('pitch',angle,'deg travel',dx,'mm interference per bed mm3',*hit)
  if angle==0:assert max(hit)<.01
print('Rigid imposed rotation cannot pass through a bed. Real lift-off, tilt, jam and restraint reactions require contact geometry and test.')
