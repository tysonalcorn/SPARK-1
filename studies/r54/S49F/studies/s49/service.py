# SPDX-License-Identifier: MIT
"""Continuous stroke bounds, inspection examples and retention challenges. No operational interface."""
from drawer import *
from geom import box
import numpy as np,itertools
def receiver():
 Q={}
 # Two independently anchored, machined forks on hypothetical independent stands.
 for s in [1,-1]:
  # x stroke 443 from home to end wall. Outer lip first engages at dx 11.
  # 7x18 runners at Y 50, 1 mm below tray. Keep Ø6 lock driver corridors clear.
  a=put(173,46.5,207,740,53.5,239)
  rib=put(173,53.4,207,740,106,217)
  side=put(173,97,216,740,106,250)
  cap=put(293,92.6,245.5,740,98,250)
  end=put(725,45,215,740,98,249)
  Q['catch'+str(s)]=match(s,a.fuse(rib,side,cap,end).clean())
 return Q
def exercise(A):
 Q=receiver()
 H,L,F,C=slidekeys(A);I=set(A)-L-F-C
 B={k:box(v)for k,v in (A|Q).items()}
 def report(t,k,s,scene):
  cand=[j for j in sorted(scene)if j!=k and near(B[j],bbox(s),-.00001)]
  for j in cand:
   r=common(s,Q[j] if j in Q else A[j])
   pairs.append([t,k,j,r,0])
  hit=[p[2] for p in pairs[-len(cand):] if p[3]>.001] if cand else []
  checks.append([t,k,len(cand),len(hit),' '.join(hit),0])
 checks=[];pairs=[]
 for k in F-{'shield'}:
  a,b,c,d,e,f=B[k]
  report('01 face drive',k,xrod(d+.01,(b+e)/2,(c+f)/2,3,175),set(A))
 # shield union via box solids for main lip path, and sampled shape at near displacements
 for n in [0,1,2,4,8,16,22,32,50,90,120]:report('02 shield '+str(n),'shield',A['shield'].translate((n,0,0)),C|L|I)
 for k,q in Q.items():
  for n in [0,12,30,65,100,120,160,186]:report('03 dock offset '+str(n),k,q.translate((n,0,0)),C|L|I)
 for k in L:
  report('04 locks',k,xrod(98.01,69*(1 if k[-1]=='L' else -1),234,3,368),I|C|set(Q))
  report('05 screw out',k,xrod(94.001,69*(1 if k[-1]=='L' else -1),234,3.55,297),I|C|set(Q))
 # Rear of head starts at 94. Outward clearance for head, cylinder shank below floor of dog.
 for k in C:
  if k=='tray49':
   for m,(x,y,d) in enumerate([(-70,73,78),(78,82,185),(185,96,282)]):
    report('06 plate '+str(m),k,put(x,-y,240,d+443,y,244),I|set(Q))
  else:
   a,b,c,d,e,f=B[k]
   report('06 follower',k,put(a,b,c,d+443,e,f),I|set(Q))
 for k in sorted(C):
  a,b,c,d,e,f=B[k];y=(b+e)/2;z=(c+f)/2;x=(a+d)/2
  if k.startswith(('toe','S48_lug_')):
   report('07 bench underside',k,post(x,y,c-140,2.55,139.99),C)
  if k.startswith('link49'):
   report('08 links unplumbed',k,post(x,y,f+.01,3,130),{t for t in C if not t.startswith('J')})
  if k.startswith('S48_face'):
   i=k.split('_')[2];report('09 detached '+i,k,xrod(d+.01,y,z,2.4,125),{t for t in C if t.startswith(('cold'+i,'iGVD'+i,'S48_face_'+i))})
 for k in H:
  if not k.startswith('tie49'):continue
  a,b,c,d,e,f=B[k];x=(a+d)/2;y=(b+e)/2;g=post(x,y,f+.01,3.2,190)
  report('10 anchor late',k,g,I)
  report('11 anchor bare',k,g,{j for j in I if B[j][5]<390 or j.startswith('C30_post')})
 for k in [j for j in A if j.startswith('B49_M4')]:
  a,b,c,d,e,f=B[k];x=(a+d)/2;y=(b+e)/2
  report('12 battery lid early',k,post(x,y,f+.01,2.6,86),{j for j in I if B[j][5]<390 and not j.endswith('_lid')})
  report('13 battery lid exterior absent',k,post(x,y,f+.01,2.6,86),{j for j in I if not j.endswith('_lid')})
 for flag,rows in [('motion',checks),('motion-close',pairs)]:wr(flag,'step id near failures obstacles release' if flag=='motion'else'step id peer mm3 release',sorted(rows))
 print(len(checks),len(pairs),[r[:5]for r in checks if r[3]][:12],flush=True)
 if '--quick'not in sys.argv:
  a=Path('exchange/Receiver-study.step')
  cq.exporters.export(cq.Compound.makeCompound(list(Q.values())),str(a))
  s=cq.importers.importStep(str(a)).val().Solids()
  assert len(s)==2 and all(t.isValid()for t in s)
  wr('service-fixture','id kg error_mm3 release',[[j,t.Volume()*2.70e-6,abs(q.Volume()-t.Volume()),0]for (j,q),t in zip(Q.items(),s)])
if __name__=='__main__':
 if '--quick'in sys.argv:
  A=retrofit(load(Path('../../work/bay.zip').read_bytes()))[0]
 else:A=take('S49')
 exercise(A)

