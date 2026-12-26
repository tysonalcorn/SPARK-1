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
L=loadshape(get('L20'),'table')
categories={r['id']:r['role']for r in table('L20','all-mass')}
for role in ('collar foot','drive foot','guard','frame'):
 subset={k:p for k,p in L.items() if categories[k]==role}
 pairs=sorted((gap(p,q),i,j)for i,p in subset.items()for j,q in A.items())
 best=1e8;count=0;hit=None
 for d,i,j in pairs:
  if d>best+1e-5:break
  dist=subset[i].distance(A[j])
  if dist<best:best=dist;hit=(i,j)
  if dist<1e-5:count+=1
 print(role,'direct touching pairs',count,'min mm',round(best,5),hit,flush=True)
# End access follows +X. A swept prism is exact for pure translation of a box.
t=[['pack','floor_of_bare_case','guard_each_side','outward_X','nearest','gap_mm','touch_or_hit_count','touch_or_hit','release']]
for row in table('EE42','mass'):
 if row['base']!='MP400'or row['pack']not in ('N40','N50'):continue
 L,W,H=[float(row['case_'+axis]) for axis in 'lwh']
 for mm in (0,3,5,7,10):
  start=480
  for dx in [0,500]:
   q=cq.Solid.makeBox(L+2*mm+dx,W+2*mm,H+2*mm,(-L/2-mm,-W/2-mm,start-mm))
   n,d,hits=nearest(q,A)
   t.append([row['pack'],start,mm,dx,n,d,len(hits),' '.join(hits),0])
   print(row['pack'],'Z480',mm,dx,n,d,len(hits),flush=True)
write('bay.csv',t)
print('Boxes only. Excludes every module beyond those 241 bodies. No insertion, support, casing or service claim.')
