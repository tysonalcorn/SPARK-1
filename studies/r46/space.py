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
# Negative-space study only. These are fictitious upright cases. No battery orientation is assumed permissible.
for X,Y,Z in [(247,148,313),(250,155,315),(270,170,300),(265,185,290)]:
 for pad in [0,5]:
  for dx in (0,500):
   s=cq.Solid.makeBox(X+pad*2+dx,Y+pad*2,Z+pad*2,(-X/2-pad,-Y/2-pad,480-pad))
   n,d,H=nearest(s,A)
   print((X,Y,Z),'growth',pad,'outward',dx,'nearest',n,'mm',d,'contacts',len(H),'examples',H[:2])
del A['Fit_T8_U1_front_L'], A['Fit_T8_U1_front_R']
for X,Y,Z in [(247,148,313),(250,155,315),(270,170,300),(265,185,290)]:
 pad=5
 s=cq.Solid.makeBox(X+pad*2+500,Y+pad*2,Z+pad*2,(-X/2-pad,-Y/2-pad,480-pad))
 n,d,H=nearest(s,A)
 print((X,Y,Z),'two skins omitted, all hardware retained, 5 growth, 500 outward',n,d,len(H))
print('No physical part, pack rotation, structural suitability, existing equipment fit, lift, wiring or battery handling is proposed or approved.')
