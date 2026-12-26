# SPDX-License-Identifier: MIT
"""Sequenced access based on final solids. Full movement requires separate fixture and control."""
from assembly import *
D=load((out/'S46-full.zip').read_bytes())
bounds={k:bbox(v)for k,v in D.items()}
pods={r['member'] for r in read((out/'pod-groups.csv').read_bytes())}
cart={r['id']for r in read(Path('traction/cart.csv').read_bytes()) if r['group']in ('cart','cap')}
assert len(cart)==31
tests=[];pairs=[]
def pose(step,key,x,m,obs):
 before=len(pairs);bad=[]
 for j,v in m.items():
  b=bbox(v)
  for k in sorted(obs-set(m)):
   if near(b,bounds[k]):
    a=common(v,D[k])
    if a>1e-4:bad.append(k)
    pairs.append([step,key,x,j,k,round(a,6)])
 tests.append([step,key,x,len(m),len(obs),len(pairs)-before,len(bad),' '.join(sorted(set(bad)))])
def offset(ids,t):return {k:D[k].translate(t) for k in ids}
wheel={k for k in D if k[1:5]in ('aft_','fore') and k[:1]in 'RL' and k.endswith(('bolt','tread','plug','head','body'))}
assert len(wheel)==28
full=set(D)
physical=full-{'D24_exclusion','S25_dummy'}
before=physical-pods-wheel
for k,v in pick('drivers').items():
 pose('bare driver',k,0,{k:v},before)
 if 'tie' in k:
  for d in (0,4,15,31,57,111,189):
   pose('tie entry',k,d,offset([k],(0,d if k[0]=='L' else -d,0)),before)
for t in ('Lfore','Rfore','Laft','Raft'):
 module={k for k in wheel if k.startswith(t) and k.endswith(('body','head','tread'))}
 for d in (0,1,3,8,11,18,25,48,82,142,191):
  pose('wheel envelope',t,d,offset(module,(0,d if t[0]=='L' else -d,0)),physical-pods-{k for k in wheel if k.startswith(t)})
for k in ('S46_return','S46_apron','S46_rear'):
 f={'S46_return':[2,3],'S46_apron':[1847,1850,1853],'S46_rear':[0,1]}[k]
 fast={('bezel_M3_' if i>100 else 'S45_M4x30_')+str(i)for i in f}
 assert fast<=physical
 for d in (.1,1,4,7,20,45,68,95,112,135,160,220):
  pose('loop access',k,d,offset([k],(d,0,0) if k.endswith('apron') else (0,-d,0)),physical-fast)
for i,(x,z) in enumerate([(-56,417),(-56,445),(-24,417),(-24,445)]):
 k='S45_M4x30_'+str(i)
 for tag,r,y in [('driver',3.6,-209),('head',3.5,-205),('shank',2,-175)]:
  pose('loop '+tag,k,r,{k:cq.Solid.makeCylinder(r,500+y,(x,-500,z),(0,1,0))},physical)
for i,y in zip([1847,1850,1853],[-308,-216,-140]):
 k='bezel_M3_'+str(i);pose('loop tray',k,0,{k:cq.Solid.makeCylinder(2.75,125,(345.1,y,445),(1,0,0))},physical)
for d in [0,.5,3,10,32,66,90,125,175,216,266,322,355,415,460,500]:
 pose('cart', 'as dressed',d,offset(cart,(d,0,0)),physical-cart)
wr('staging','test group challenge_n movers fixed pairs hits obstacles',tests)
wr('staging-pairs','test group challenge_n id other mm3',pairs)
for g in sorted(set(t[0]for t in tests)):
 r=[t for t in tests if t[0]==g]
 print(g,len(r),sum(t[5]for t in r),sum(t[6]>0 for t in r),sorted(set(y for t in r for y in t[-1].split())),flush=True)
