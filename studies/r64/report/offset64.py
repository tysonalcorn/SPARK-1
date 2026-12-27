# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
from itertools import product
d=Path(sys.argv[1])
def read0(n):return read(d,n)
items={i['id']:list(map(float,i['bounds'].split()))for i in read0('inset')}
active=[r for r in read0('occupancy')if r['test']=='inset'and 'sweep'not in r['path']]
assert len(active)==42 and not sum(int(i['obstacles'])+int(i['lids'])for i in active)
# Axis separation in YZ; all three pairs share positive X length. Independent local errors.
errors=[(0,0)]+list(product((-2,2),(-1,0,1)))
def rect(b,change):
 offset,angle=change
 a=angle*pi/180
 return ((b[1]+b[4])/2+offset,(b[2]+b[5])/2+offset,(b[4]-b[1])/2,(b[5]-b[2])/2,a)
def rad(p,angle):
 return p[2]*abs(cos(angle-p[4]))+p[3]*abs(sin(angle-p[4]))
def sep(p,q):
 return max(abs((p[0]-q[0])*cos(t)+(p[1]-q[1])*sin(t))-rad(p,t)-rad(q,t)
            for t in (p[4],q[4],p[4]+pi/2,q[4]+pi/2))
for name in ('D0','D1','CF'):
 a,b=(items[name+str(i)]for i in range(2))
 assert a[0]==b[0] and a[3]==b[3]
 R={(i,j):sep(rect(a,i),rect(b,j))for i,j in product(errors,repeat=2)}
 assert all(x>0 for k,x in R.items() if (0,0) in k)
 print(name,'nominal mm, negative axes /49, worst signed separation mm and witness',
       R[(0,0),(0,0)],sum(v<0 for v in R.values()),round(min(R.values()),4),min(R,key=R.get))
 if name.startswith('D'):
  lo,hi=0.,1.
  for _ in range(48):
   mid=(lo+hi)*.5
   if min(sep(rect(a,(2,u*mid)),rect(b,(-2,v*mid))) for u,v in product((-1,1),repeat=2))<0:hi=mid
   else:lo=mid
  print(name,'first opposed tilt contact degrees in matched displacement family',round(hi,5))
print('Single reservation checks are independent. Simultaneous errors remain conditional on mounting datum correlation.')
for r in read0('occupancy'):
 if r['test']=='inset' and 'sweep' in r['path']:
  print('Across cover',r['part'],'obstructed by',r['ids'] or 'lid only','lid count',r['lids'])

