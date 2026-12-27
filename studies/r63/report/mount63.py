# SPDX-License-Identifier: MIT
"""Two-box gauge at G58 wheel lines in the G57BE study, with the same retirement list as the G58 comparison.
Conservative keepouts only. No motor is modeled, qualified or purchased."""
import sys,hashlib,io,zipfile,csv
from pathlib import Path
import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from functools import lru_cache
def bounds(o):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(o.wrapped,b,False,False);return b.Get()
def close(a,b):
 return all(max(a[k],b[k])<min(a[k+3],b[k+3])-1e-5 for k in range(3))
def hit(box):
 a=bounds(box)
 return tuple(sorted(k for k,(s,b)in fixed.items()if close(a,b) and s.intersect(box).Volume()>0.0001))
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='65e23faa63d94922fc50c06ba58950c50a5571ac4cd7710f07189fbf5c30737b'
with zipfile.ZipFile(p) as f:
 allparts=dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
fixed={k:(s,bounds(s))for k,s in allparts.items() if not k.startswith(('LF_','RF_','LB_','RB_','B53_LF_','B53_LB_','GR_st'))}
print('G57BE native',len(allparts),'retained',len(fixed),'axis aligned housing keepouts, all mm')
for key in ('LF','RF','LB','RB'):
 x=176 if key[1]=='F' else -198
 sy=1 if key[0]=='L' else -1
 def box(xc,zc,ax):
  return cq.Solid.makeBox(90,ax,90,(xc-45,sy*face-ax*(sy>0),zc-45))
 for space in (5,25,57):
  face=206-space
  conflicts=hit(box(x,75,65.2))
  print(key,'standoff',space,'axle housing hits',len(conflicts),','.join(conflicts[:6])or '-')
  for depth in (105.6,143.2):
   rows=[]
   for dx,dz,label in [(-90 if x>0 else 90,0,'in'),(0,90,'up'),(90 if x>0 else -90,0,'out'),(0,-90,'down')]:
    if abs(x+dx)+45>315 or 75+dz-45<0:
     rows.append(label+'=boundary');continue
    mates=hit(box(x+dx,75+dz,depth))
    rows.append(label+'='+str(len(mates))+(' '+','.join(mates[:3])if mates else ''))
   print(' ',depth,' '.join(rows))

