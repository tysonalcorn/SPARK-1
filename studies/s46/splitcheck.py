# SPDX-License-Identifier: MIT
from supplement import *
D=load((out/'S46-full.zip').read_bytes())
assert set(T)<=set(D)and len(set(M)&set(D))==4
U=D|diff
assert len(U)==2063
save(p/'S46-split.zip',U)
cq.exporters.export(cq.Compound.makeCompound(list(diff.values())),str(p/'split.step'))
rs=cq.importers.importStep(str(p/'split.step')).val().Solids()
rr=[]
for i,(k,q)in enumerate(zip(diff,rs,strict=True)):
 assert q.isValid()
 r=diff[k]
 rr.append([i,k,q.Volume(),abs(r.Volume()-q.Volume())/max(1,r.Volume()),math.dist(bbox(q),bbox(r)),int(k in D),'terminal reserve' if k.endswith('_space')else'review only'])
wr('split-step','ordinal id mm3 relative_error bbox_change_mm replaces_id basis',rr)
assert not verify(U,diff,'split-installed')
B={k:bbox(v)for k,v in U.items()}
tests=[]
def check(stage,a,d,who,obs,axis=None):
 hits=[];n=0
 for k in who:
  q=U[k].translate((0,d,0)) if axis is None else axis
  b=bbox(q)
  for j in sorted(obs):
   if j in who or not near(B[j],b):continue
   n+=1;v=common(q,U[j])
   if v>1e-4:hits.append(j)
 tests.append([stage,a,d,len(who),n,len(hits),' '.join(sorted(set(hits)))])
for side,s in [('L',1),('R',-1)]:
 for part,extras in [('tail',['heel_flash']),('nose',[]),('mid',['flash'])]:
  suffix=['W9_'+side+'_'+x for x in [part+'_sweep',part+'_crown']+extras]
  gr=set(suffix)|{k for k in D if k.startswith('P9_'+side+'_'+part+'1')}
  for k in sorted(gr):
   if k.endswith('captive'):
    x,y,z,X,Y,Z=B[k]
    gauge=cq.Solid.makeCylinder(2.4,45,((x+X)/2,s*272.42,(z+Z)/2),(0,s,0)).fuse(cq.Solid.makeCylinder(14,85,((x+X)/2,s*317.42,(z+Z)/2),(0,s,0)))
    check('driver',k,0,{k},U,gauge)
  for d in (0,.5,1,2,4,8,14,30,58,100,140,218,300):
   check('panel',side+part,s*d,gr,U)
 outer={k for k in U if k in T or (k.startswith('P9_'+side+'_') and any(k.startswith('P9_'+side+'_'+t+'1') for t in ('nose','mid','tail')))}
 sw=box(-165,min(s*177,s*608),205.01,165,max(s*177,s*608),333)
 mov={side+'_space',side+'_tray',side+'f_1290',side+'a_1290'}
 obs=set(U)-mov-{k for k in M if '_M4_'in k}
 for case,env in [('closed',obs),('flash',obs-(outer-{f'W9_{side}_flash'})),('open',obs-outer)]:
  check('drawer-'+case,side,350,{'travel'},env,sw)
wr('split-service','group id mm movers close hits obstacles',tests)
for g in sorted(set(r[0]for r in tests)):
 t=[r for r in tests if r[0]==g];print(g,len(t),sum(r[5]>0 for r in t),set(y for r in t for y in r[-1].split()),flush=True)

