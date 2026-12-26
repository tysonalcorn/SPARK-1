# SPDX-License-Identifier: MIT
"""Detached split-bay alternate. Preserve lower edges and exact P9 seats."""
from assembly import *
import sys
p=Path('split')
def bridge(k):
 return dict(zip([r['id']for r in read((p/(k+'.csv')).read_bytes())],cq.Shape.importBrep(str(p/(k+'.brep'))).Solids(),strict=True))
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def vault(t,depth,lower):
 a=63-t;b=116-t;h=339-t
 return (cq.Workplane('XZ',origin=(0,depth,0)).moveTo(-238+t,lower).lineTo(-238+t,276).threePointArc((-175-a/2**.5,276+a/2**.5),(-175,h)).lineTo(178,h).threePointArc((178+b/2**.5,223+b/2**.5),(294-t,223)).lineTo(294-t,lower).close().extrude(depth-(174 if not t else 172)).val())
def generate(D):
 arch=vault(0,272.5,220).cut(vault(2.8,269.5,215))
 T={}
 for loc,l,r in [('mid',-98,98),('nose',100,304.1),('tail',-244,-100)]:
  k='W9_L_'+loc+'_crown'
  band=D[k].intersect(box(-280,170,170,315,280,220))
  roof=arch.intersect(box(l,171,219,r,273,342))
  q=band.fuse(roof).clean()
  print(k,bbox(q),len(q.Solids()),q.isValid(),flush=True)
  assert q.isValid() and len(q.Solids())==1
  T[k]=q
  old=k.replace('crown','sweep')
  T[old]=D[old]
 for k in ('W9_L_flash','W9_L_heel_flash'):T[k]=D[k]
 for k,v in list(T.items()):T[k.replace('_L_','_R_')]=v.mirror('XZ')
 return T
if __name__=='__main__':
 D=load(Path('../../work/W.zip').read_bytes()) if '--fast'in sys.argv else load((out/'S46-full.zip').read_bytes())
 T=generate(D);G={k:v for k,v in bridge('side_pack').items()if '_cover' not in k}
 print(len(T),len(G))
 save(p/'crowns.zip',T)
 rows=[[k,v.Volume(),v.Volume()*1.27e-6,*v.Center().toTuple()]for k,v in T.items()]
 wr('split-cover','id mm3 kg x y z',rows)
 print('cover mass',sum(i[2]for i in rows),flush=True)
 total=D|G|T
 print('seated',len(total),flush=True)
 bad=verify(total,T,'split-upper')
 print('clashes',bad[:10],flush=True)
 for side,s in [('L',1),('R',-1)]:
  for j in ('nose','mid','tail'):
   k='W9_'+side+'_'+j+'_crown'
   print(k,round(T[k].distance(G[side+'_space']),3),round(T[k].distance(G[side+'_tray']),3),flush=True)

