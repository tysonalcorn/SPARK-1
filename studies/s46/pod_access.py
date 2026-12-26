# SPDX-License-Identifier: MIT
"""Independent ordered wheel pod release. Parked sweeps are sampled and lack load credit."""
from assembly import *
D=load((out/'S46-full.zip').read_bytes())
B={k:bbox(q)for k,q in D.items()}
tests=[];pairs=[];groups=[]
def check(group,key,stage,moving,obs):
 hits=[]
 count=0
 for k,s in moving.items():
  b=bbox(s)
  for j in obs:
   if j==k or not near(B[j],b):continue
   mm=common(s,D[j]);count+=1
   pairs.append([group,key,stage,k,j,round(mm,6)])
   if mm>1e-4:hits.append(j)
 tests.append([group,key,stage,len(moving),len(obs),count,len(hits),' '.join(sorted(set(hits)))])
def rod(x,y,z,s,r,l):
 return cq.Solid.makeCylinder(r,l,(x,y,z),(0,s,0))
skins={k for k in D if k.startswith(('P9_','W9_')) and ('door'in k or 'nose0'in k or 'tail0'in k or 'mid0'in k or k.startswith(('P9_R_lid','P9_L_lid','P9_L_back','P9_R_back','P9_L_stop','P9_R_stop'))or any(k.endswith(t)for t in ['_cap','_socket','_halo','_hub','_heel_tab','_vent_border','_nose_flash']))}
for side,sg in [('L',1),('R',-1)]:
 for loc in ('nose','tail','mid'):
  group=side+'_'+loc;sub=side+'_'+loc
  trim={'nose':['cap','socket','halo','hub','nose_flash'],'tail':['heel_tab'],'mid':['vent_border']}[loc]
  moving={k:D[k]for k in D if k=='W9_'+group+'_door' or k.startswith('P9_'+sub+'0') or k in ['W9_'+side+'_'+x for x in trim] or (loc=='nose' and k.startswith(tuple('P9_'+side+'_'+n for n in ['lid','stop','back'])))}
  groups.extend([[group,j]for j in moving])
  for j,q in moving.items():
   if not j.endswith('captive'):continue
   x,t,z,X,T,Z=B[j];x=(x+X)/2;z=(z+Z)/2
   for r in (1.6,2.4):
    bit=rod(x,sg*272.42,z,sg,r,41).fuse(rod(x,sg*313.42,z,sg,14,80))
    check('access',j,r,{j:bit},D)
  obs=[k for k in D if k not in moving]
  for y in (0,.5,2,6,11,18,36,62,98,145,215):
   check('release',group,y,{k:q.translate((0,sg*y,0)) for k,q in moving.items()},obs)
  for angle in (-1.5,-.65,.65,1.5):
   screw=next(k for k in moving if k.endswith('captive'))
   x,y,z,X,Y,Z=B[screw];z=(z+Z)/2
   check('crooked-4mm',group,angle,{k:q.translate((0,sg*4,0)).rotate((0,sg*273,z),(1,sg*273,z),angle) for k,q in moving.items()},obs)
for k,b in pick('drivers').items():
 check('driver-final',k,0,{k:b},D)
 check('driver-open',k,0,{k:b},set(D)-skins)
wr('pod-tests','group key challenge moving fixed close hits obstacles',tests)
wr('pod-pairs','group key challenge moving stationary mm3',pairs)
wr('pod-groups','group member',groups)
for label in sorted(set(t[0]for t in tests)):
 sel=[t for t in tests if t[0]==label]
 print(label,len(sel),sum(t[5]for t in sel),sum(t[6]>0 for t in sel),set(s for t in sel for s in t[-1].split()),flush=True)

