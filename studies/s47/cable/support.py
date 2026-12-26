# SPDX-License-Identifier: MIT
"""Independent C47 subchecks. Inputs must match check47.py."""
from pathlib import Path
import cadquery as cq, io, zipfile, csv, math, sys, hashlib, itertools
cq.Shape._bool_op.__defaults__=(False,)
def load(p):
 with zipfile.ZipFile(p)as z:
  return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
source=Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='39d9d3356116165c514d094479863feeba2f49bf704c7cac340882d4992aaa5e'
A=load(source);N=load('overlay.zip');A.update(N)
def common(v,q):return sum(abs(t.Volume())for t in v.intersect(q).Solids())
def emit(name,header,data):
 with open(name+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(data)
results=[]
for s,l in [(1,'L'),(-1,'R')]:
 # In the crown frame sweep complete C47 bounding prism inboard by 350 mm.
 prism=cq.Solid.makeBox(58,396,44,(-216,-199,224))
 if s==-1:prism=prism.mirror('XZ')
 crown=A['W9_'+l+'_tail_crown']
 assert abs(A[l+'guard'].BoundingBox().zmin-331)<1e-4
 shield=cq.Solid.makeBox(322,423,2,(-161,-169,331))
 if s==-1:shield=shield.mirror('XZ')
 for t in ('mid','nose','tail'):
  c=A['W9_'+l+'_'+t+'_crown']
  results.append([l,'shield_sweep_'+t,'0-350',common(shield,c),c.distance(shield)])
 results.append([l,'continuous_tail_prism','0-350',common(crown,prism),crown.distance(prism)])
 for idx,z in enumerate([230,262]):
  # Rear tool unchanged except neighboring packs and guard now present.
  for o in ['a_1290','f_1290','guard']:
   v=A[l+o];drv=cq.Solid.makeCylinder(3.5,132,(-344,s*175,z),(1,0,0))
   results.append([l,'cap_with_modules_'+str(idx),o,common(drv,v),drv.distance(v)])
 for y,z in itertools.product((-2,0,2),(-2,0,2)):
  q=A[l+'loom'].translate((0,s*y,z))
  for key in [l+'_tray',l+'guard',l+'a_1290']:
   results.append([l,'loom_YZ_'+str((y,z)),key,common(q,A[key]),q.distance(A[key])])
emit('continuity','side challenge witness overlap_mm3 gap_mm',results)
print([r for r in results if r[-1]<.1 or 'tail'in r[1]])
# Scenarios only. No friction, ideal edge stop, no bolt grade or pullout credit.
loads=[]
for F in [10,25,50]:
 for toe in [7,4,2]:
  e=25+2
  M=F*e;peak=M/toe
  loads.append([F,e,M,toe,peak,F,peak/(math.pi*(3.5**2-2.25**2)),F/(4*3),F/(math.pi*(15**2-11**2)),0])
emit('pull','pull_N offset_mm torque_Nmm lever_mm tension_N shear_N avg_head_MPa avg_wall_hole_MPa avg_collar_MPa release',loads)
t=[]
for position,dr,rw in [(2,0,0),(2,.25,.25),(2,.6,.6),(2.5,0,0),(3,0,0)]:
 d=math.hypot(position,position)
 t.append([position,dr,rw,4-d-dr-rw,3-position-dr-rw,4-d-dr-rw,0])
emit('tolerance','xyz_offset_each_mm moving_size_budget_mm fixed_size_budget_mm wire_radial_mm axial_mm flange_radial_mm release',t)
