# SPDX-License-Identifier: MIT
"""Independent closed-form wheel-load and yaw limits for a rigid chassis on equal vertical springs."""
from pathlib import Path
import sys, math, csv
root=Path(sys.argv[1])
def read(k):
 with (root/(k+'.csv')).open()as f:return list(csv.DictReader(f))
g=9.80665
delta=[r for r in read('signed')if r['study']=='station']
bodies={}
for r in read('loaded'):
 if r['study']!='station':continue
 m=float(r['kg']); q=[float(r[k])for k in 'xyz'];key=r['name'],r['config']
 bodies['six',*key]=(m,*q)
 prev=m-float(r['delta'])
 bodies['old',*key]=(prev,*[(m*v-sum(float(t[k])*float(t['kg'])for t in delta))/prev for k,v in zip('xyz',q)])
def solve(body,d,grade,mu,bias,rate,dx=0,dy=0,push=0,yaw=0,h=0,k=400):
 # Numerical units N, mm. Bias is positive intrusion under RF. Signs refer to direction of travel.
 m,x,y,z=body; s=z-75; W=m*g/math.hypot(1,grade);h0=W*grade-m*g*rate
 # Orthogonal load modes total, longitudinal imbalance, transverse imbalance, warp.
 A=(W*(x+dx+11-s*bias/748)-d*(z*h0+h*push))/(187-W*s/(748*k))
 B=W*(y+dy+s*bias/966)/(241.5-W*s/(966*k))
 C=-k*bias
 N=[(W+A+B+C)/4,(W+A-B-C)/4,(W-A+B-C)/4,(W-A-B+C)/4]
 assert min(N)>5
 # Lateral moment balance fixes the total horizontal force on each side.
 L=(h0*(1+B/W)+push+yaw/241.5)/2
 R=h0+push-L
 mus={'uniform':(.6,.6),'dryplus':(.8,.8),'splitL':(.2,.6),'splitR':(.6,.2)}[mu]
 envelope=[]
 for loss in (-1,0,1,2,3):
  can=[]
  for j,H in enumerate([L,R]):
   unrestrained=sum(min((12 if rate else 10)/.1125,mus[j]*N[i]/1.5)for i in [j,j+2]if i!=loss)
   can.append(unrestrained-abs(H))
  envelope.append(min(can+([-max(L,R)]if rate else [])))
 return envelope,N,(L,R)
def floor(a,b='old',rate=None,stiff=400):
 return solve(bodies[b,a['pose'],a['ledger']],int(a['d']),float(a['grade']),a['mu'],float(a['RF_mm']),
              float(a['rate'])if rate is None else rate,int(a['dx']),int(a['dy']),k=stiff)
s=read('smooth')
for a in s:
 gaps,loads,sides=floor(a)
 bad=' '.join(n for n,b in zip(['LF','RF','LB','RB'],gaps[1:]) if b<0)
 assert bad==a['blocked'],(a,bad)
for rate in [.025,.05]:
 z=[a for a in s if float(a['rate'])==rate]
 print('Split, %.3f g. B44 %d/%d matched all four fault identities per row. Joined %d/%d.'%(rate,sum(int(a['all_loss'])for a in z),len(z),sum(min(floor(a,'six')[0])>=0 for a in z),len(z)))
# One unpowered right or left tire leaves the other solely responsible for that side.
# At flat profile the feasible interval is convex (all forces affine in deceleration).
for posed in ('park','reach'):
 subset=[a for a in s if a['pose']==posed and a['rate']=='0.025']
 def worst(rate,biases):
  return min((min(floor(a,'six',rate)[0][1:]),i) for i,a in enumerate(subset) if abs(float(a['RF_mm']))<=biases and float(a['grade'])<0)
 for b in [0,.5]:
  lo,hi=0.,.05
  assert worst(lo,b)[0]>=0 and worst(hi,b)[0]<0
  for _ in range(36):
   mid=(lo+hi)/2
   if worst(mid,b)[0]>=0:lo=mid
   else:hi=mid
  fail,i=worst(.025,b);a=subset[i]
  print('Joined %s, RF offset up to %.1f mm. Common downhill ceiling %.6f g, weakest .025 g force margin %.3f N.'%(posed,b,lo,fail))
door=read('door')
def model(t,b='old'):
 return solve(bodies[b,'reach','growth'],1,0,t['grip'],0,.05 if t['task']=='stop'else 0,
              push=float(t['N']),yaw=1000*float(t['moment']),h=float(t['z']))
for t in door:
 e,_,_=model(t)
 assert (e[int(t['free'])+1]>=-1.e-7)==bool(int(t['under'])),t
for task in ['hold','stop']:
 rows=[a for a in door if a['task']==task and float(a['N'])>38]
 print('38.295 N %s. B44 %d/%d matched. Joined %d/%d.'%(task,sum(int(a['under']) for a in rows),len(rows),sum(model(a,'six')[0][int(a['free'])+1]>=0 for a in rows),len(rows)))
for hand in [-1,1]:
 a=next(t for t in rows if int(t['hand'])==hand)
 m=bodies['six','reach','growth'][0]
 forces=model(a,'six')[2]
 plus=max(forces)
 _,_,rest=model(a|{'task':'hold'},'six')
 stop_min=.05*max(rest)/(max(rest)-plus)
 print('Joined hand %+d, kinematic .05 g stop requires forward push %.3f N on one track. Pure brake sign requires at least %.5f g before grip checks.'%(hand,plus,stop_min))
print('Model only. Instant independent brake allocation, assumed ground and compliance. No route or control authorization.')

