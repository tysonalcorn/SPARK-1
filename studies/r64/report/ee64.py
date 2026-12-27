# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
e=Path(sys.argv[1])
def get(n):return read(e,n)
# Independently reconstruct every interval from torque stress, empirical placeholders and recorded time.
D=defaultdict(list)
for r in get('duty'):
 k,c,kg,route=[r[i] for i in ('motor','case','kg','route')]
 t=float(r['Nm']);rpm=7.64
 cold=c=='cold'; hot=cold or c=='road'
 heat=(1+.00393*80 if hot else 1.)
 if k=='HG':
  gear=.65
  cu=(10.4*24-25*35*pi/30/gear)*(t/25)**2*(1.21 if hot else 1)
 else:
  gear=.8;cu=1.5*.39*(t/2.36)**2*(1.1 if hot else 1)
 m=4*(t*pi*rpm/30/gear+cu*heat+2.4)
 fl=float(r['meter_floor']);moving=fl>9.6
 wheel=max(fl,m)*(1.25 if c=='road' and moving else 1)
 coil=moving*(120 if c=='bfk' else 60)*(1.21/.9 if cold else 1)
 dc=1 if k=='RS' else (.85 if cold else .92)
 B=(wheel/dc+27.192+(72.16-8.85*(c=='eco')+coil)/(.76 if cold else .82))/(.94 if cold else 1)
 eq(wheel,r['drive']);eq(B,r['traction'])
 D[k,c,kg,route].append((float(r['s']),float(r['upper']),B))
def plan(trace,Wh):
 U=D=T=0
 for t,u,d in trace:
  T+=max(0,min(t,(Wh-U)*3600/u,(Wh-D)*3600/d))
  U+=u*t/3600;D+=d*t/3600
 return U,D,T/60
cap=dict(new=48*30*.8,aged=48*30*.8**2,aged0=48*30*.8**2*.85,sample=1355.4*.8**2*.85,cold=1355.4*.9*.8**2*.65)
for r in get('energy'):
 key=tuple(r[i] for i in ('motor','case','kg','route'))
 w=cap[r['state']];eq(w,r['each'])
 for key2,value in zip(('U','D','elapsed'),plan(D[key],w)):eq(value,r[key2])
print(len(D),'cases,',sum(map(len,D.values())),'intervals,',len(get('energy')),'pack screens. Power inputs remain conditional.')
w=cap['aged0']
def trace(m,c='stock',route='mixed3',s='aged0'):
 return plan(D['HG',c,m,route],cap[s])
print('HG 3h margins Wh per independent rail and minutes available')
for c,s in [('stock','aged0'),('stock','sample'),('bfk','aged0'),('cold','cold')]:
 for m in ('130','131.41664191','133.18964191','139.83193068'):
  a,b,t=trace(m,c,s=s)
  print(c,s,m,round(cap[s]-a,2),round(cap[s]-b,2),round(t,2))
# Use growth directly, no addition of a second 3 kg allowance or implicit retirement.
growth=get('growth')
for q in growth:eq(float(q['raw'])+float(q['extra_head'])+5.0975071+float(q['brake_kit'])-4.4-float(q['retired_reserve']),q['total'])
low,high='130','139.83193068'
b=trace(low)[1];slope=(trace(high)[1]-b)/(float(high)-130)
eq(b+slope*1.41664191,trace('131.41664191')[1])
print('Mixed 3h secant Wh/kg and exhaustion mass kg',round(slope,4),round(130+(w-b)/slope,3))
for r in growth:
 if r['host']=='reserve' and float(r['extra_head'])>0:
  mass=float(r['total'])
  if mass>float(high):continue
  margin=w-b-(mass-130)*slope
  print('L40 substitution, brake kg / reserve retired kg / kg / Wh / extra continuous W at pack',r['brake_kit'],r['retired_reserve'],round(mass,3),round(margin,3),round(margin/3,3))
for key in ('mixed4','survey'):
 u,d,t=trace('133.18964191',route=key)
 print('133.19 kg',key,'Wh required, minutes to first rail limit',round(u,2),round(d,2),round(t,2))
for r in get('sharing'):
 load=float(r['total_W'])*float(r['busiest_share']);eq(load/24,r['higher_A']);eq(600-load,r['spare_pair_leg'])
for P in [4*10.4*24,4*10.4*24*1.1,1200]:
 print('Assumed aggregate W, largest allowable share of one 600W branch, hot loss per half at 85%',round(P,2),round(600/P,4),round(P*(1/.85-1)/2,2))
for q in get('L40_coincident'):
 v=float(q['V']);i=float(q['I']);r=float(q['ohm'])
 if not v:continue
 eq(v+i*r,q['Voc']);eq(v*i,q['W'])
print('L40 coincidence voltages and power balanced',len(get('L40_coincident')))
print('Envelope exclusions per type/position; shaft seat never established')
gau=get('brake_gauges')
for key in sorted(set((r['kind'],r['side'])for r in gau)):
 q=[i for i in gau if (i['kind'],i['side'])==key]
 print(*key,sum(int(r['conflicts'])>0 for r in q),'/',len(q),'positive conflicts',sum(int(r['shaft_seat_proven']) for r in q),'seated')

