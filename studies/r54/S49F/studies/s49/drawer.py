# SPDX-License-Identifier: MIT
"""Front entry controller cartridge. Digital inspection only."""
from basis import *
from hardware import screw,xrod
import sys
def slidekeys(A):
 anchors={k for k in A if k.startswith(('rail49','tie49'))}
 locks={k for k in A if k.startswith('lock49')}
 face={k for k in A if k.startswith(('front85_','front-85_'))}|{'shield'}
 carrier={k for k in A if k.startswith(('cold','S48_lug_','S48_face_','iGVD','mast85','mast-85','toe-85_','toe85_','tray49','dog49','link49')) or k=='protected_volume' or k in {'J'+str(i)+s for i in range(4)for s in ['1','-1']}}
 return anchors,locks,face,carrier
def retrofit(D):
 N={};dens={};gone={k for k in D if k.startswith(('S48_M5x20_','S48_post_')) or k=='service_plinth'}
 assert len(gone)==9
 def new(k,q,r=2.7):
  q=q.clean();assert q.isValid() and len(q.Solids())==1,k
  N[k]=q;dens[k]=r
 t=put(-70,-73,240,78,73,244).fuse(put(78,-82,240,185,82,244),put(185,-96,240,282,96,244))
 for x in [-65,-1,63,127]:
  for y in (-42,42):t=t.cut(post(x,y,239,1.7,6))
 for x in [-33,31,95,157]:
  t=t.cut(cq.Workplane('XY',origin=(x,0,239)).box(43 if x!=157 else 37,68,7,centered=(True,True,False)).edges('|Z').fillet(9).val())
 for s,l in [(1,'L'),(-1,'R')]:
  for x in (267,278):t=t.cut(post(x,85*s,239,2.25,6))
  for i,(a,b,x) in enumerate([(-70,-46,-62),(46,78,62)]):
   q=put(a,52,228,b,80,240).fuse(put(a,73.85,240,b,80,249),put(a,66.5,244.9,b,74,249))
   q=q.cut(post(x,60,227,2.9,15),post(x,60,234.55,5,8))
   if i:q=q.cut(xrod(65,69,234,2,17),cq.Solid.makeCone(0,1.65,1,(64,69,234),(1,0,0)))
   new('rail49_'+l+str(i),match(s,q))
   new('tie49_'+l+str(i),screw(x,s*60,234.55,5,12,5,8.5,4),7.85)
  q=put(78,56,228,94,81,240).cut(xrod(77,69,234,2.45,19))
  for j,y in enumerate([62,76]):
   t=t.cut(post(86,s*y,239,2.25,7));q=q.cut(post(86,y,230.5,2,11),cq.Solid.makeCone(0,1.65,1,(86,y,229.5)))
   new('link49_'+l+str(j),screw(86,s*y,244,4,12,4,7,3),7.85)
  new('dog49_'+l,match(s,q))
  new('lock49_'+l,screw(94,s*69,234,4,25,4,7,3,'X'),7.85)
 new('tray49',t)
 A={k:v for k,v in D.items()if k not in gone};A.update(N)
 return A,dens,gone
if __name__=='__main__':
 D=load(Path('../../work/bay.zip').read_bytes())if '--quick'in sys.argv else load((p/'S48.zip').read_bytes())
 A,N,gone=retrofit(D)
 print(len(A),len(N),flush=True)
 save(out/'drawer.zip',{k:A[k]for k in N})
 print('net',sum(A[k].Volume()*rho*1e-6 for k,rho in N.items())-sum(float(r['kg'])for r in csvin(p/'ledger.csv')if r['id']in gone),flush=True)
 verify(A,N,'local')
 for s in slidekeys(A):print(len(s),sorted(s)[:8],flush=True)

