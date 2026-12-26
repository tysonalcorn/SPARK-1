"""Read the revised rails, both cover subsets and G42 gauge. Check a translating rectangular clearance volume only."""
from verify import *
import cadquery as cq, math
from functools import lru_cache
def loadshape(z,k,ids=None):
 path=zipfile.ZipFile(io.BytesIO(z.read(k+'.zip')))
 if ids is None:ids=path.read('order.txt').decode().splitlines()
 return dict(zip(ids,cq.Shape.importBrep(io.BytesIO(path.read('assembly.brep'))).Solids(),strict=True))
@lru_cache(None)
def bounds(q):
 b=q.BoundingBox();return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def gap(a,b):
 x=bounds(a);y=bounds(b)
 return math.sqrt(sum(max(0,x[i]-y[i+3],y[i]-x[i+3])**2 for i in range(3)))
def nearest(part,env):
 minimum=1e8;name='';touch=[]
 d=sorted((gap(part,q),n)for n,q in env.items())
 for lb,n in d:
  if lb>minimum+.00001:break
  k=part.distance(env[n])
  if k<minimum:minimum=k;name=n
  if k<.00001:touch.append(n)
 return name,round(minimum,6),touch
A=loadshape(get('G42'),'studies/g42/results/Envelope',[r['id']for r in table('G42','adapter')])
for k in ('front','back'):
 r=table('S42',k);b=loadshape(get('S42'),'studies/s42/results/'+k,[x['id']for x in r])
 for row in r:
  n=row['id']
  if row['group']=='bench envelope'or n in A or '218' in n.split('_'):continue
  A[n]=b[n] if '855'in n.split('_')else b[n].translate((0,0,45))
assert len(A)==241,len(A)
# The mount axes are probes only. Confirm that a through-hole is not present.
plate=A['adapter']
for x,y in [(x,y) for x in (-140,140)for y in (-78,0,78)]:
 sh=cq.Solid.makeCylinder(2.5,13,(x,y,411))
 volume=sh.intersect(plate).Volume()
 assert abs(volume-sh.Volume())<1e-4
 print('Plate at axis',x,y,'all 13 mm of D5 witness still occupied',round(volume,4))
# Extra battery offsets for follow-up only. Test translating the EE42 envelope with 5 mm growth.
for case,L,W,H in [('N40',300,171,144),('N50',298,206,145)]:
 for x in [0,2,4,6]:
  pad=5
  p=cq.Solid.makeBox(L+2*pad+500,W+2*pad,H+2*pad,(x-L/2-pad,-W/2-pad,480-pad))
  n,d,t=nearest(p,A)
  print(case,'X',x,'5mm reserve outward sweep, min',d,'mm to',n,'contacts',t,'X+ excess over modeled side skins',round(x+L/2+pad-151.68,3))
# These witnesses cover no OEM parts, harnesses, fasteners or battery handling.

