# SPDX-License-Identifier: MIT
"""Six tool cylinders vs six box reservations and L51 cable vs EE74.
Partial local comparison using the final S69 monitor offsets."""
from pathlib import Path
import cadquery as cq
import csv,math,sys
s,e,l=map(Path,sys.argv[1:])
def read(path):
 with path.open() as f:return list(csv.DictReader(f))
def common(a,b):return sum(x.Volume() for x in a.intersect(b).Solids())
def cad(p):return cq.importers.importStep(str(p)).val().Solids()
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
lead=cad(e/'rightangle.step')
head={}
for r,p in zip(read(l/'module51.csv'),cad(l/'module51.step'),strict=True):
 assert abs(float(r['mm3'])-p.Volume())<0.001
 head[r['id']]=p
hits=[(k,i,v)for k,p in head.items() for i,q in enumerate(lead) if (v:=common(p,q))>1e-5]
assert [(k,i)for k,i,v in hits]==[('control_boot',0)],hits
assert abs(head['control51'].distance(lead[0]))<1e-5
print(f"15 x 4 cross checks. Retaining the L51 boot with EE74 arc39 overlaps {hits[0][2]:.4f} mm3.")
print("With the boot excluded the cable and arc meet at (-45, 0, 783) mm. No other positive volumes detected.")
d={r['id']:float(r['dz'])for r in read(s/'out/panel_index.csv')}
relay=[box(-47.5,y,630.5,72.5,y+22.5,728.5)for y in (-23.5,1)]
mon=[]
for i,y in enumerate([-45.5,-69.5,28,52]):
 dz=d['E73_panel_MM20_'+str(i)]
 mon.append(box(-42,y,621.2+dz,72.5,y+17.5,737.8+dz))
def count(assort):
 out=[]
 for a in range(30,390,60):
  x,y=30*math.cos(math.radians(a)),30*math.sin(math.radians(a))
  tool=[cq.Solid.makeCylinder(r,h,(x,y,z))for r,h,z in [(2.75,165,715),(9,44,671)]]
  idx=[i for i,p in enumerate(assort) if any(common(o,p)>1e-6 for o in tool)]
  if idx:out.append((a,idx))
 return out
a,b=count(relay),count(mon)
assert len(a)==6 and b==[(90,[2]),(270,[0])],(a,b)
r={x['check']:x for x in read(l/'integration51.csv')}
assert int(r['driver_closed']['hit_cases'])==6 and int(r['driver_clear_electronics']['hit_cases'])==0
print("Six M4 tool positions blocked by two relay boxes. Even without those boxes,")
print("the S69 monitor envelopes block handles at +90 deg (MM20_2) and +270 deg (MM20_0).")
print("These are lower bounds. The L51 cleared-bay row does not prove access with the new monitors installed.")
