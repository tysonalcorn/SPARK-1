# SPDX-License-Identifier: MIT
"""Restricted sensitivity checks for illustrated covers, without fabrication approval."""
from base import *
A=load('return.zip')
rows=[];loads=[]
for k,x,ids in [('S46_rear',-56,[0,1]),('S46_return',-24,[2,3])]:
 s=A[k];centre=s.Center();sg=s.Volume()*.00127
 for n in [1,4.5]:
  force=n*sg*9.80665/1000
  mx=abs(centre.y+186)*force*.001
  my=abs(centre.x-x)*force*.001
  loads.append([k,n,round(sg,6),force,mx,my,mx/.028,math.hypot(my/.028,force/2)])
 for angle in [0,.5,1,1.5,-1.5]:
  for dx in [-.25,0,.25]:
   q=s.rotate((x,0,431),(x,1,431),angle).translate((dx,0,0))
   for i in ids:
    b=D['S45_M4x30_'+str(i)]
    volume=sum(abs(v.Volume())for v in q.intersect(b).Solids())
    rows.append([k,angle,dx,'M4_'+str(i),round(volume,6)])
   for j in ['1705-S25_line','S46_return' if x==-56 else 'S46_rear']:
    sh=(D|A)[j]
    volume=sum(abs(v.Volume())for v in q.intersect(sh).Solids())if near(bb(q),bb(sh)) else 0
    rows.append([k,angle,dx,j,round(volume,6)])
table('offset.csv','moved rotation_Y_deg dX_mm other overlap_mm3',rows)
table('loads.csv','cover case_g solid_mass_g gravity_N Mx_Nm My_Nm couple_N ideal_shear_N',loads)
print('cases',len(rows),'hits',sum(r[-1]>.0001 for r in rows))
