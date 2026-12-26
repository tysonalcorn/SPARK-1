# SPDX-License-Identifier: MIT
"""Independent EE46A check, no study generators. 3-D obstacle count by finite differences."""
from cad import *
import numpy as np
from collections import Counter
a=source('SPARK-1-EE46A-review.zip','e751afed8d9888c8adbcd3b400eb54d46b76571c01e33422e30b16bc3a7ed420')
e=source('SPARK-1-EE46-review.zip','b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae')
inert=source('SPARK-1-EE46-inert.zip','341bc3c9f2fc725691437a7895e01a3f3fffe8486c7d9adf4416324fbd5c22b6')
def tab(n,p='snapshot'):return table('hardware/electrical/ee46a/'+p+'/'+n+'.csv',a)
def res(n):return tab(n,'tables')
def ee(n):return table('hardware/electrical/ee46/'+n+'.csv',e)
def gg(n):return table('studies/g45/results/'+n+'.csv',g)
def boxes(rows):return {r['id']:tuple(map(float,r['bounds'].split()))for r in rows}
def vec(r,w='kg'):return np.array([1]+[float(r[q])for q in 'xyz'])*float(r[w])
release=[n for n in a.namelist()if '/tables/' in n]
assert len(release)==20 and sum(len(table(n,a))for n in release)==4845
base=[r for r in ee('tables/updated_mass')if r['head']=='schedule' and float(r['wheel'])==5 and float(r['bay'])==20]
increment=sum(vec(r)for r in tab('rev-metal'))-sum(vec(r)for r in gg('support_mass'))
head=lambda data:sum(vec(r,'g')for r in data)/1000
L23=tab('L23-centres'); L24=tab('centres')
assert abs(head(L23)[0]-4.654805)<1e-5
B={r['id']:r for r in L24}
print('Support and head kg',sum(float(r['kg'])for r in tab('rev-metal')),increment[0],head(L23)[0],head(L24)[0])
# One changed row in later working head ledger. No extrapolation to a finished L24.
r=B['rotor']
adj=np.array([.842693249,0.,0.,.842693249*945.9731692420596])-vec(r,'g')/1000
hub=vec(B['K24_SL09_hub'],'g')/1000
print('Rotor delta g, hub reserve g',adj[0]*1e3,hub[0]*1e3)
for h in base:
 for d in (80,90):
  v=vec(h)+increment+head(L24)-head(L23)+np.array([0,0,0,16.5*.063])
  if d==90:v+=np.array([1,-12.6,-263,930])*.43
  ref=next(q for q in res('offset_roller')if q['mode']=='retain_remainder'and q['pose']==h['pose']and int(q['shoulder'])==d)
  assert np.max(abs(v-vec(ref,'mass')))<.0001
  if h['pose']!='park':continue
  for k,w in [('gauge',v),('catalog',v-hub),('revised rotor + catalog',v-hub+adj)]:
   m=w[0];x,y,z=w[1:]/m
   front=(x+202)/378; right=(236-y)/472
   c=9.80665*m*1.5
   run=math.sqrt(.00635*(.135-.00635))
   limit=(23.6/c-.055*.0675/4)/run
   print(d,k,'kg xyz',*[round(p,6) for p in (m,x,y,z)],'FR cutoff/corner upper',round(limit,5),round(min(front,right),5),'critical Nm',round(c*(.055*.0675/4+min(front,right)*run),4))
   assert max(0,front+right-1)<limit<min(front,right)
print('Matched offset retained pose masses and moments',2*len(base))
g0=boxes(gg('pod'));station=boxes(gg('access'))
zone={k:b for k,b in boxes(tab('zone')).items()if k not in g0}
rev=boxes(tab('rev-vehicle'))
assert len(rev)==2010 and set(rev)==set(zone)|set(boxes(tab('rev-gear')))
assert max(abs(x-y)for key,b in (zone|boxes(tab('rev-gear'))).items()for x,y in zip(b,rev[key]))<=.000101
gauge=ee('gauges/parts')
ases=0;tested=0
for j in ('rev-drivers','rev-gear'):
 for p in gauge:
  b=list(map(float,p['bounds'].split()))
  b[3]+=500 if p['group']in ('cart','fixture','cap') else 0
  targets=boxes(tab(j))
  assert not any(ov(b,q) for q in targets.values())
  ases+=1;tested+=len(targets)
print('Swept upper groups x item modes',ases,'AABB pairs',tested)
assert ases==198
native=cq.Shape.importBrep(io.BytesIO(inert.read('assembly.brep'))).Solids()
before=dict(zip(inert.read('order.txt').decode().splitlines(),map(bounds,native),strict=True))
floor=np.array([-270,-158,35])
# Each box contributes eight signed corners. Prefix sums give local overlap multiplicity.
def conflicts(sizes,objects):
 axes=[np.arange(k,k+t-d+1)for k,t,d in zip(floor,(540,316,160),sizes)]
 vol=np.zeros(tuple(len(i)+1 for i in axes),dtype=np.int16)
 pairs=[]
 for key,q in objects.items():
  seg=[]
  for i in range(3):
   if q[i]>=axes[i][-1]+sizes[i]-1e-5 or q[i+3]<=axes[i][0]+1e-5:break
   blocked=np.nonzero((axes[i]+sizes[i]>q[i]+1e-5)&(axes[i]<q[i+3]-1e-5))[0]
   if not len(blocked):break
   seg.append((blocked[0],blocked[-1]+1))
  if len(seg)!=3:continue
  pairs.append((key,seg))
  for ix in itertools.product((0,1),repeat=3):
   vol[tuple(seg[i][j]for i,j in enumerate(ix))]+=(-1)**sum(ix)
 for i in range(3):np.cumsum(vol,axis=i,out=vol)
 grid=vol[:-1,:-1,:-1]
 p=np.unravel_index(np.argmin(grid),grid.shape)
 hits=sorted(n for n,r in pairs if all(a<=x<b for x,(a,b)in zip(p,r)))
 assert len(hits)==grid[p]
 return [grid.size,np.count_nonzero(grid==0),len(hits),' '.join(map(str,floor+p)),' '.join(hits)]
shapes=[(252,87,87),(262,97,97),(282,166,74),(300,180,89),(282,186,99)]
out=[]
for variant,scene,tools in [('G45',before,{}),('G46a',zone|boxes(tab('gear')),boxes(tab('drivers'))),('G46b',rev,boxes(tab('rev-drivers')))]:
 obstacles=scene|{'tool-'+k:v for k,v in station.items()}|{'new-'+k:v for k,v in tools.items()}
 for x,y,z in shapes:
  for dims in [(x,y,z),(y,x,z)]:
   q=conflicts(dims,obstacles)
   out.append([variant,' '.join(map(str,dims)),*q])
   assert q[1]==0
 print(variant,sum(r[2]for r in out[-10:]),'translations, min blockers by shape',[r[4]for r in out[-10:]])
 assert sum(r[2]for r in out[-10:])==22831114
# identify how much of the challenge remains when no wrenches or fixtures are credited
for d in (shapes[0],shapes[2]):
 q=conflicts(d,rev)
 print('Installed only',d,q)
 out.append(['G46b-no-tools',' '.join(map(str,d)),*q])
save('lower.csv','scene dims grid free least_obstructions xyz least_example',out)

