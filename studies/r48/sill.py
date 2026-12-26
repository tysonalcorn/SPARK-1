"""Rigid 135 mm front wheels vs unrelieved full-width step. No steering or load-deflection credit."""
from paired import *
import math
z=zipfile.ZipFile('inputs/SPARK-1-G44-review.zip')
read=lambda s:z.read('studies/g44/results/'+s)
p=dict(zip([r['id']for r in csvs(read('pod_space.csv'))],cq.Shape.importBrep(io.BytesIO(read('pod_space.brep'))).Solids(),strict=True))
for side,sgn in [('F',1),('A',-1)]:
 for pos in ('L','R'):
  tag=side+pos
  t=p[tag+'_tread'];m=p[tag+'_reserve']
  x=t.Center().x;r=t.BoundingBox().zlen/2
  a=m.BoundingBox();lead=sgn*((a.xmax if sgn>0 else a.xmin)-x)
  for h in [3.,5.,6.35]:
   face=math.sqrt(2*r*h-h*h)
   edge=x+sgn*face
   step=cq.Solid.makeBox(200,800,h,(edge-(200 if sgn<0 else 0),-400,0))
   v=sum(q.Volume()for q in m.intersect(step).Solids())
   assert abs(v-(lead-face)*a.ylen*max(h-a.zmin,0))<.001
   print(tag,'height',h,'reserve gap',round(a.zmin-h,4),'first nominal tire contact mm from axle',round(face,4),'reserve intrusion mm3',round(v,4),'earlier mm',round(lead-face,4)if v else 0)
print('signed tire minus axle-to-reserve-corner radius mm (not ground clearance)',67.5-math.hypot(63,67.5-5))
grid=csvs(read('route.csv'))
for mu in [.35,.6]:
 q=[float(t['reaction_high'])*mu*.0675 for t in grid if float(t['mu'])==mu]
 print('largest no-slip contact torque Nm at mu',mu,max(q),'75 to slip ratio',75/max(q))
print('crawl rpm at 30 and 60 mm/s',*[v*60/(135*math.pi) for v in (30,60)])
x=csvs(read('contact.csv')); y=[q for q in x if abs(float(q['a'])-.166)<1e-6 and abs(float(q['b'])-.236)<1e-6 and float(q['lip'])==6.35 and float(q['mu'])==.6]
print('stress range',len(x),'peak torque',max(float(t['needed_Nm'])for t in x),'nominal high-grip sample',len(y),'screen hits',sum(int(t['ordinary_screen'])for t in y))
