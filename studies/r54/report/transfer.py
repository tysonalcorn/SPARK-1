"""R54 exact parked G50 and S49F receiver comparison. Unpowered digital study only."""
import csv,sys
from pathlib import Path
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
p=Path('../S49F/studies/s49'); d=Path('../G50/studies/g50/results')
if Path('../derived/drive/check.py').is_file():
 sys.path.insert(0,'../derived/drive')
 import check
 scene=check.alternative()
else:
 order=[r['id']for r in csv.DictReader((d/'alternate.csv').open())]
 scene=dict(zip(order,cq.Shape.importBrep(str(d/'alternate.brep')).Solids(),strict=True))
assert len(scene)==2335
groups=list(csv.DictReader((p/'out/handled-ids.csv').open()))
def members(s):return {r['id']for r in groups if r['scope']==s}
T=members('front drawer');F=members('shield and 4 screws');L={k for k in scene if k.startswith('lock49')}
assert len(T)==62 and len(F)==5 and len(L)==2 and not ((T|F|L)-scene.keys())
R={'fork_'+str(j):v for j,v in enumerate(cq.importers.importStep(str(p/'exchange/Receiver-study.step')).val().Solids())}
I={k:scene[k]for k in sorted(scene)if k not in T|F|L}
def box(v):
 b=v.BoundingBox();return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def axis_box(b,e=0):return cq.Solid.makeBox(b[3]+e-b[0],b[4]-b[1],b[5]-b[2],b[:3])
B={k:box(v)for k,v in (scene|R).items()}
def compare(title,pieces,host):
 hits=[];count=0
 for key,v in pieces:
  a=box(v)
  for j,v2 in host.items():
   b=B[j]
   if any(min(b[i+3],a[i+3])-max(a[i],b[i])<1e-5 for i in range(3)):continue
   count+=1
   w=sum(abs(s.Volume())for s in v.intersect(v2).Solids())
   if w>1e-4:hits.append((key,j,round(w,5)))
 print(title,len(pieces),'gauges / candidates',count,'positive',len(hits),hits[:12])
 return hits
bay={k:v for k,v in scene.items() if k not in F}
compare('face unfastened',[(x,scene['shield'].translate((x,0,0)))for x in range(0,121,5)],bay)
compare('receiver travel',[(str(x)+k,v.translate((x,0,0)))for x in range(0,190,5)for k,v in R.items()],bay)
compare('lock tool and screw',[(s,cq.Solid.makeCylinder(r,h,(x,69*s,234),(1,0,0))) for s in [-1,1]for x,r,h in [(98.01,3,368),(94.001,3.55,297)]],{k:v for k,v in (bay|R).items()if k not in L})
gauges=[(k,axis_box(B[k],443))for k in sorted(T) if k!='tray49']
gauges+=[('plate',axis_box((a,-w,240,b,w,244),443))for a,w,b in [(-70,73,78),(78,82,185),(185,96,282)]]
compare('straight stroke 443 mm conservative',gauges,I|R)
from math import asin,degrees
for dz in [0,-.4]:
 for x in [.1,1]:
  a=degrees(asin((1-dz)/(204+x)))
  poses=[(k,scene[k].translate((x,0,0)).rotate((78,0,240),(78,1,240),a)) for k in sorted(T)]
  rec={k:v.translate((0,0,dz)) for k,v in R.items()};B.update({k:box(v)for k,v in rec.items()})
  compare('free pitch at first nose support, lift %g stroke %g'%(dz,x),poses,I|rec)

