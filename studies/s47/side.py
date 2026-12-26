"""Challenge the vertical module removal failure with a supervised, cold side withdrawal geometry.
Straight swept prisms only. Requires independently guarded fixture, retention and disconnects."""
from base47 import *
A=load((out/'S47-recovery.zip').read_bytes())
B={k:bbox(t)for k,t in A.items()}
S=[];seq=[];shadow=[]
for p,s in [('L',1),('R',-1)]:
 group=[k for k in A if (k.startswith((p+'_post',p+'_tray',p+'flag','C47_'+p,p+'loom',p+'guard'))or k in [p+'a_1290',p+'f_1290'])and '_M6_'not in k]
 posts=[k for k in A if k.startswith(p+'_post') and '_M6_'in k]
 assert len(posts)==4
 skin=[k for k in A if k.startswith(('W9_'+p+'_','P9_'+p+'_'))]
 for k in group:seq.append([p,k,*B[k],0])
 live=[k for k in A if k not in group+posts+skin+[p+'mates']]
 for k in group:
  b=list(B[k]);b[4 if s>0 else 1]+=s*220
  for j in live:
   if near(b,B[j]):
    q=bx(*b);v=common(q,A[j]);S.append([p,k,j,v,0])
    if v>.001:
     for d in [0,1,6,15,35,55,80,115,170,220]:
      m=A[k].translate((0,s*d,0))
      v2=common(m,A[j])if near(bbox(m),B[j])else 0
      shadow.append([p,k,j,d,v2,0])
 for k in posts:
  b=B[k]
  q=flipped(s,cq.Solid.makeCylinder(3.2,204,(A[k].Center().x,146,171),(0,1,0)))
  bolt=flipped(s,cq.Solid.makeCylinder(5.05,231,(A[k].Center().x,115,171),(0,1,0)))
  # The starting thread passes through its own bore, so use an actual swept screw from the outboard face.
  for tip,t in [('drive',q),('clear head',flipped(s,cq.Solid.makeCylinder(5.05,200,(A[k].Center().x,146,171),(0,1,0))))]:
   for j in live+group:
    if near(bbox(t),B[j]):S.append([p,k+' '+tip,j,common(t,A[j]),0])
 print(p,len(group),[r for r in S if r[0]==p and r[3]>.001][:12],flush=True)
wr('side-stack','side id x0 y0 z0 x1 y1 z1 release',seq)
wr('side-obstacles','side member neighbor overbound_mm3 release',S)
wr('side-falsify','side member neighbor shift_mm actual_mm3 release',shadow)
print(len(S),len(shadow),sum(r[4]>.001 for r in shadow))
