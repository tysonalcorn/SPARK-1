# SPDX-License-Identifier: MIT
"""Constant-gauge two-channel upper island lid. No modification to D power shelf."""
from basis import *
def pan():
 # 1.5 mm 5052-H32 study. Two 45 degree offset pairs. R2 inside, R3.5 outside.
 d=1.5*(math.sqrt(2)-1)
 T=[(-329,315),(-302,315),(-299,318.0),(-259,318.0),(-256,315),(-233,315),(-230,318.0),(-193,318.0),(-190,315),(-170,315)]
 U=[(a+b*d,y+1.5)for (a,y),b in zip(T,[0,-1,-1,1,1,-1,-1,1,1,0])]
 A=cq.Workplane('YZ',origin=(-194,0,0)).polyline(T+U[::-1]).close().extrude(451).val()
 sel={2.:[],3.5:[]}
 for e in A.Edges():
  if abs(e.Length()-451)>.01:continue
  _,y,z=e.Center().toTuple()
  if y<-328 or y>-171:continue
  sel[2. if min(abs(z-318.0),abs(z-316.5))<.02 else 3.5].append(e)
 from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
 B=BRepFilletAPI_MakeFillet(A.wrapped)
 for r,ee in sel.items():
  assert len(ee)==8
  for e in ee:B.Add(r,e.wrapped)
 B.Build();q=cq.Shape.cast(B.Shape())
 assert q.isValid()
 return q
def mod(D):
 from hardware import screw
 roof=pan()
 K={};old={'U_roof'}
 for i,x in enumerate([-188.5,251.5]):
  for y in (180,244.5,309):
   old.add(f'U_deck_M4_{i}_{y}')
   k=f'B49_M4_{i}_{y}'
   K[k]=screw(x,-y,316.5,4,8,2.2,7.6,2.5)
   roof=roof.cut(post(x,-y,314,2.25,4))
 assert old<=D.keys()
 K['B49_lid']=roof.clean()
 return {k:t for k,t in D.items()if k not in old}|K,{k:2.70 if k=='B49_lid'else 7.85 for k in K},old
if __name__=='__main__':
 D=load(Path('../../work/bay.zip').read_bytes())
 A,N,gone=mod(D)
 print('net',sum(A[k].Volume()*rho*1e-6 for k,rho in N.items())-sum(float(r['kg'])for r in csvin(p/'ledger.csv')if r['id']in gone),flush=True)
 verify(A,N,'roof')
 b=A['B49_lid']
 for k in ['U_aft_lid','U_fore_lid','U_guide0','U_guide1','U_bridge1','U_bridge0']:
  print(k,b.distance(A[k]),flush=True)
 print('area',pan().Volume()/451)

