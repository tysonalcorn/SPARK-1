# SPDX-License-Identifier: MIT
"""Post-contact correction with removable skin. Excludes loading, capture and cable mobility."""
from base47 import *
from collections import Counter
A=load((out/'S47-recovery.zip').read_bytes())
N={};R=[];C=[];H=[];W=[]
for p,s in [('L',1),('R',-1)]:
 fi=lambda q:flipped(s,q)
 key='T8_L0_rear_'+p;t=A[key]
 q=t.cut(fi(bx(-64,127,150,-18,165,180))).clean()
 print(key,len(q.Solids()),q.isValid(),q.Volume()-t.Volume(),flush=True)
 if len(q.Solids())>1:
  # Report islands separately. Never retain floating fragments.
  solids=sorted(q.Solids(),key=lambda t:-t.Volume())
  for v in solids[1:]:W.append([p,'loose fragment',v.Volume(),*v.Center().toTuple()])
  q=solids[0]
 for a,i in [(q,1),(t,-1)]:R.append([key,i,a.Volume()*1.27e-6*i,*a.Center().toTuple(),0])
 N[key]=q
A.update(N)
save(out/'side-release-study.zip',N)
wr('skin-removal-mass','key sign kg x y z release',R)
wr('skin-fragment','side issue mm3 x y z',W)
B={k:bbox(t)for k,t in A.items()}
sub=read((out/'side-stack.csv').read_bytes())
for p,s in [('L',1),('R',-1)]:
 fi=lambda q:flipped(s,q)
 group=set(r['id']for r in sub if r['side']==p)
 obs={k:t for k,t in A.items() if k not in group and k!=p+'mates'and not k.startswith(('P9_'+p+'_','W9_'+p+'_'))and not(k.startswith(p+'_post')and '_M6_'in k)}
 def test(x,k,method='swept box',tool=False):
  b=bbox(x);hits=[];nearby=0
  for j in (obs.keys()|group if tool else obs):
   if k==j or not near(b,B[j]):continue
   nearby+=1
   v=common(x,A[j])
   if v>.001:hits.append(j+'='+str(round(v,4)))
  H.append([p,k,method,nearby,len(hits),' '.join(hits),0])
 for k in sorted(group):
  if k in [p+'_post-41',p+'_post57']:
   x=-41 if k.endswith('41')else 57
   for i,b in enumerate([(x-21,128,151,x+21,140,179),(x-6,140,158,x+6,252,169),(x-6,185,169,x+6,197,205),(x-6,239,169,x+6,251,205)]):
    test(fi(bx(*b[:4],b[4]+220,b[5])),k,'post cell '+str(i))
  else:
   b=list(B[k]);b[4 if s>0 else 1]+=s*220
   test(bx(*b),k)
 for x in [-56,-26,42,72]:
  for z,r,start in [('driver',3.2,146),('screw head',5.05,140)]:
   test(fi(cq.Solid.makeCylinder(r,353-start,(x,start,171),(0,1,0))),str(x),z,True)
wr('side-restudy','side id scope tested hits names_mm3 release',H)
print(len(H),[r for r in H if r[4]],flush=True)
cq.exporters.export(cq.Compound.makeCompound(list(N.values())),'exchange/rear-panels.step')
check=cq.importers.importStep('exchange/rear-panels.step').val().Solids()
assert len(check)==2 and all(t.isValid()for t in check)
save(out/'S47-lower-study.zip',A)

