# SPDX-License-Identifier: MIT
"""L41 independent budget, tolerance and stopping checks. No equipment interface."""
from pathlib import Path
from decimal import Decimal as D
import csv, math, sys
source=Path(sys.argv[1])
def rows(key):
 with (source/(key+'41.csv')).open(encoding='utf-8') as f:
  return list(csv.DictReader(f))
def subtotal(x,k):return sum(float(r[k]) for r in x)
for g in ('parked','yaw comparison','unplaced'):
 t=[r for r in rows('head') if r['group']==g]
 if g=='unplaced':
  print(g,len(t),'unresolved records')
  continue
 m=subtotal([r for r in t if r['kg']not in ('bundle','TBD')],'kg')
 print(g,len(t),'records known signed kg',round(m,6))
 if g=='parked':delta=m-7.301
assert round(delta,5)==.45058
for r in rows('combined'):
 y=float(r['origin'])+delta
 assert abs(y-float(r['kg']))<1e-6
 if r['pose'] in ('reach','reach_bus'):
  print(r['vehicle'],r['pose'],'kg',round(y,4))
s=rows('service')
for stage in ('bench','closed','rail_closed','foot_closed','web_closed'):
 z=[q for q in s if q['stage']==stage]
 print('blocked',stage,sum(int(q['hits'])>0 for q in z),'of',len(z))
for mode,limit in [('fixed',.025),('centered',.05)]:
 q=[r for r in rows('machine')if r['mode']==mode]
 for r in q:
  assert int(r['bind'])==(float(r['offset'])>limit)
 print('10.03 - 9.98,',mode,'first bind sampled mm',min(float(t['offset'])for t in q if int(t['bind'])))
def peak(w,k):return max(float(r['peak']) for r in rows('beam')if r['metric']==k and float(r['web'])==w)
for w in (1,.1,-1,0):
 n=peak(w,'M5_N')
 print('web',w,'M5 peak N / proof ratio / max seat movement mm',round(n,2),round(n/8230,4),round(peak(w,'seat_motion_mm'),4))
assert peak(1,'M5_N') < 8230 < peak(-1,'M5_N')
gap=min(float(s['gap'])for s in rows('sweep')if s['case']=='R63')
assert abs(gap-.38)<1e-5
print('unloaded R63 residual minus independent movement envelope (not a collision count) mm',round(gap-peak(1,'seat_motion_mm'),4))
for r in rows('response'):
 if (r['model'],r['share'],r['mode'])!=('P1fast_end','1.0','challenge'):continue
 J,t,rpm,A,T,B,lost=[float(r[k]) for k in ('J','delay','rpm','assist','drive','B','lost')]
 t/=1000
 c=float(r['cut']or r['delay'])/1000
 assert c<=t
 w=rpm*math.pi/30
 wb=w+(A*t+T*c)/J
 net=B-A-(0 if r['cut']else T)
 if net<=0:
  assert not r['deg']
  print(r['event'],'no arrest, net Nm',round(net,3))
  continue
 angle=lost+math.degrees(w*t+(A*t*t/2+T*c*(t-c/2))/J+wb*wb*J/(2*net))
 assert abs(angle-float(r['deg']))<3e-6
 print(r['event'],'degree',round(angle,4),'net Nm',round(net,4),'angle within 10 degrees',angle<=10)
r=next(r for r in rows('coil')if (r['id'],r['Temp'],r['control'])==('P1_option','0','10'))
p=float(r['V'])**2/float(r['R'])/float(r['eta'])+10
for key,power in [('pick',p),('run',p+.54/.87+.72/.85),('surge',p+2.16/.87+.72/.85)]:
 assert abs(power-float(r[key]))<1e-5
 print(key,'W',round(power,4),'remaining vs 25 W',round(25-power,4))
b=[t for t in rows('BOM')if t['scope']!='yaw only']
for currency in ['USD','EUR']:
 cost=sum(D(t['extended'])for t in b if t['currency']==currency and t['extended']!='TBD')
 print('priced lots',currency,cost)
 if currency=='USD':usd=cost
print('unpriced support lines',sum(t['extended']=='TBD'for t in b))
for case in ['lean','planning','high']:
 q=[r for r in rows('shop')if r['case']==case and r['scope']=='base']
 cost=usd+sum(D(t['allowance'])+D(t['hours'])*D(t['rate'])for t in q)
 print('parked',case,'hours',int(subtotal(q,'hours')),'USD before EUR line',cost)
 if case=='planning':assert cost==D('3474.86')


impact=1+math.sqrt(1+2*15000*1.10/220)
print('linear undamped impact factor at 220 N, 1.1 mm and 15 kN/mm',round(impact,4))
