# SPDX-License-Identifier: MIT
from localcad import *
D=load('lower.zip');T=load(sys.argv[1]);s=[]
for side,Y in [('L',177),('R',-505)]:
 cols=[k for k in T if k.startswith('W9_'+side)]
 for h in (0,.01):
  a=cq.Solid.makeBox(330,328,128-h,(-165,Y,205+h));b=bb(a)
  for k in cols:
   v=T[k]
   if not near(bb(v),b):continue
   u=sum(abs(g.Volume())for g in a.intersect(v).Solids())
   s.append([side,'blocked_draw',h,k,round(u,6)])
  print(side,h,s[-3:],flush=True)
 for k in cols:
  if not k.endswith('crown'):continue
  for p in [side+'_space',side+'_tray']:
   s.append([side,'gap_mm',0,k+' vs '+p,T[k].distance(D[p])])
write('lanes','side stage lift_mm body value',s)
