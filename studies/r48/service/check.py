"""R48 L22 service review. From the audit root run python3 -B service/check.py with CadQuery 2.7."""
import csv,io,hashlib,zipfile,math
from pathlib import Path
import cadquery as cq
from functools import lru_cache
cq.Shape._bool_op.__defaults__=(False,)
source=Path('inputs/SPARK-1-L22-review.zip').read_bytes()
assert hashlib.sha256(source).hexdigest()=='9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb'
z=zipfile.ZipFile(io.BytesIO(source))
def rows(path):return list(csv.DictReader(io.StringIO(z.read(path).decode())))
def read(name):
 a=zipfile.ZipFile(io.BytesIO(z.read(name+'.zip')))
 return dict(zip(a.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(a.read('assembly.brep'))).Solids(),strict=True))
@lru_cache(None)
def bb(q):
 a=q.BoundingBox()
 return a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax
def cross(x,y):
 a=bb(x);b=bb(y)
 if min(min(a[i+3],b[i+3])-max(a[i],b[i]) for i in range(3))<1e-6:return 0.
 return sum(abs(s.Volume()) for s in x.intersect(y).Solids())
def mid(k):
 a=bb(D[k]);return ((a[0]+a[3])/2,(a[1]+a[4])/2)
D=read('joint')
assert len(D)==1964
scope={r['id']:r['scope'] for r in rows('mass.csv')}
top={k:q for k,q in D.items() if k in scope and scope[k]!='body posts'}
post=[k for k in D if scope.get(k)=='body posts']
stays=[k for k in D if k.startswith('stay_M5_')]
feet=[k for k in D if k.startswith('case_M4_')]
assert [len(post),len(stays),len(feet)]==[6,4,6]
print('Joint solids, upper, posts',len(D),len(top),len(post),flush=True)
for k in ['mount_M4_0','crown','inner_clamp','rotor','Y_plate','outer_clamp','driver_M3_1','rotary_driver']:
 print(k,tuple(round(x,6)for x in bb(D[k])))
for k in ['mount_M4_0','crown']:
 print(k,'axis section edge radii and Z',sorted(set((round(math.hypot(v.X-25.980762,v.Y-15),4),round(v.Z,4))for v in D[k].Vertices()if 1.6<math.hypot(v.X-25.980762,v.Y-15)<6)))
print('crown to screw vol at translated cap',([(x,round(cross(D['mount_M4_0'],D['crown'].translate((x,0,0))),7))for x in [0,.01,.05,.10,.11,.15,.16]]),flush=True)
for k in ['mount_M4_0','mount_M4_1']:
 for dz in [.27,.29,.35]:
  print('longer tip',k,dz,cross(D[k].translate((0,0,-dz)),D['rotor']))
print('seat checks',flush=True)
for k in ['1662-U24_neck-1_M5x16_1','1661-U24_neck-1_M5x16_0','stay_M5_-1_-1','case_M4_0','mount_M4_0']:
 a,b=mid(k);r=math.hypot(a,b)
 facing='Y_plate' if k in post+stays else 'housing' if k in feet else 'crown'
 for dg,t in [(0,0),(.04,.1),(.1,.15),(.1,.35)]:
  d=math.radians(dg);x,y=a*math.cos(d)-b*math.sin(d)-a,b*math.cos(d)+a*math.sin(d)-b
  if dg:
   c=(1+t/math.hypot(x,y));x*=c;y*=c
  print(k,facing,dg,t,round(math.hypot(x,y),6),round(cross(D[k],D[facing].rotate((0,0,0),(0,0,1),dg).translate((x*(1-1/c) if dg else 0,y*(1-1/c) if dg else 0,0))),7),flush=True)

print('Assembly validation by staged axial sweep')
bits={(r['id'],r['order'],r['tool']):int(r['hits'])for r in rows('access.csv') if r['build']=='vehicle'}
frame=set(D)-set(top)
off={k for k in D if k in ['Y_plate','fork'] or k.startswith(('stay_','fork_M3'))}
cartridge={k for k in top if scope[k].startswith('vehicle')}
toolcases=[];failed=set()
for k in post+stays+feet:
 x,y=mid(k)
 if k in post:sign,seat,lead,bit,scene=1,871.5,4.8,2.75,frame|off
 elif k in feet:sign,seat,lead,bit,scene=1,879.,3.7,2.8,frame|off|cartridge
 else:sign,seat,lead,bit,scene=-1,870.5,4.6,3.5,off
 for typ,z,L,r in [('insert',0,28,lead),('extension',0,125,bit),('handle',125,95,15)]:
  probe=cq.Solid.makeCylinder(r,L,(x,y,seat+sign*z),(0,0,sign))
  early=[];late=[]
  for j in D:
   if j==k:continue
   h=cross(probe,D[j])
   if h>.0001:
    late.append((j,round(h,6)))
    if j in scene:early.append((j,round(h,6)))
  if late:failed.add(k)
  toolcases.append([k,typ,str(early),str(late),len(early),len(late),bits[k,'stage',typ],bits[k,'late',typ],0])
 print(k,[(t[1],t[4],t[5],t[7])for t in toolcases[-3:]],flush=True)
print('Gauge total, stage failures, blocked seats late, differing stage and late counts',len(toolcases),sum(t[4]>0 for t in toolcases),len(failed),sum(t[4:6]!=t[6:8]for t in toolcases))
with open('service/tools.csv','w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('seat tool early_contacts_mm3 late_contacts_mm3 early_count late_count old_early_count old_late_count release'.split());w.writerows(toolcases)

print('Crown receiver paired independent hole error, relief probes')
for delta in (.01,.05,.10):
 v=D['mount_M4_0'].translate((0,0,delta))
 plate=D['crown'].translate((delta,0,0))
 print('Offset mm, nominal depth clash mm3, first high line contact clash mm3',delta,cross(D['mount_M4_0'],plate),cross(v,plate))
# Full axial sweep for introducing the six M4 caps from above the housing, before the crown.
for k in feet:
 x,y=mid(k)
 raw=cq.Solid.makeCylinder(3.55,125,(x,y,879))
 assert cross(raw,D['outer_clamp'])<.0001
 bad=cq.Solid.makeCylinder(3.55,125,(x*.992,y*.992,879))
 print('Full case M4 cap travel',k,'nominal outer clamp gap',round(raw.distance(D['outer_clamp']),5),'0.472 mm inward shift obstruction mm3',round(cross(bad,D['outer_clamp']),7))
for k in ('fork_M3_-1','fork_M3_1'):
 x,y=mid(k)
 postbit=cq.Solid.makeCylinder(2.3,24,(x,y,838))
 full=cq.Solid.makeCylinder(2.3,125,(x,y,737))
 print('Fork',k,'inline mm3',cross(full,D['fork']),'short vertical mm3',cross(postbit,D['fork']))
 # This prism contains every 82 mm radial shank at ±45 deg from +Y, with radius 2.3 allowance.
 envelope=cq.Solid.makeBox(122,87,4.6,(x-61,y-2.5,835.7))
 print('Fork conservative swept L-key horizontal envelope vs fork/stay/plate',[(j,cross(envelope,D[j])) for j in sorted(off) if j!=k and cross(envelope,D[j])>.0001])
print('Geometry only. No support, assembly, force, thermal, driver reaction or operating approval.')

