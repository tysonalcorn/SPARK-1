from common import *
from collections import Counter
from multiprocessing import get_context
V=asm("joint")
assert len(V)==2033
pool=index(V)
tasks=[]
for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
 door='J24_door'+str(i)
 screw=['J24_M4_%d_%d'%(i,n)for n in (2,3)]
 for stage,r in [('nom',r)for r in table('withdraw')if int(r['quadrant'])==i]+[('drift',r) for r in table('drift') if int(r['i'])==i]:
  if stage=='nom' and r['feature']!='door':
   typ=r['feature'][:-1];j=int(r['feature'][-1])
   lo,hi,radius={'head':(145.1,175,3.75),'bit':(149.1,222,3),'grip':(222,305,14),'long':(149.1,315,3),'gripfar':(315,392,12)}[typ]
   angle=math.degrees(math.atan2(v*111,u*76))
   q=cq.Solid.makeCylinder(radius,hi-lo,(lo,12*j-6,923.8),(1,0,0)).rotate((0,0,0),(0,0,1),angle)
   tasks.append(('tool',i,typ,q,[screw[j]],int(r['clashes'])))
   continue
  if stage=='nom':
   q=V[door].translate((u*float(r['delta']),0,0))
   tasks.append(('door',i,r['delta'],q,[door]+screw,int(r['clashes'])))
  else:
   x,y,h,t=map(float,[r['x'],r['y'],r['z'],r['tilt']])
   p=(76*u,111*v,923.8)
   q=V[door].rotate(p,(p[0]+1,p[1],p[2]),math.copysign(t,h)).rotate(p,(p[0],p[1],p[2]+1),math.copysign(t,y)).translate((x,y,h))
   tasks.append(('drift'+str(t),i,(x,y,h),q,[door]+screw,int(r['n'])))
 # Include the first 2 mm left unsampled in the drift table
 for x in [0,.25,.5,1,1.5]:
  for sy,sz in itertools.product((-1,1),repeat=2):
   p=(76*u,111*v,923.8)
   q=V[door].rotate(p,(p[0]+1,p[1],p[2]),sz*.12).rotate(p,(p[0],p[1],p[2]+1),sy*.12).translate((u*x,sy*.45,sz*.45))
   tasks.append(('lead',i,(x,sy,sz),q,[door]+screw,None))
def calc(i):
 group,n,d,q,skip,expected=tasks[i]
 data=hits(q,pool,skip)
 return group,n,str(d),len(data),expected,str(data)
with get_context('fork').Pool(4) as workers:
 data=workers.map(calc,range(len(tasks)),chunksize=2)
for label in sorted(set(q[0] for q in data)):
 rows=[q for q in data if q[0]==label]
 print(label,len(rows),'blocked',sum(1 for q in rows if q[3]),'different',sum(1 for q in rows if q[4]!=None and q[4]!=q[3]))
print('Initial bind',[q for q in data if q[0]=='lead'and q[3]][:3])
with open('panel.csv','w',newline='')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['phase','panel','offset','clashes','reference','obstructions']);w.writerows(data)

