# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
e=Path(sys.argv[1])
def get(k):return read(e,k)
w=48*30*.8*.85*.8
for k in ('HG','RS'):
 for route in ('mixed3','mixed4','survey'):
  r=next(r for r in get('energy') if r['motor']==k and r['kg']=='131.41664191' and r['case']=='metered' and r['route']==route and r['state']=='aged0')
  print(k,route,'U,D Wh and minutes',*(round(float(r[j]),2) for j in ('U','D','elapsed')))
 for r in get('traction_source'):
  if r['motor']!=k or r['kg']!='131.41664191' or r['case']!='stock' or r['level']!='trace':continue
  v,R,p=map(float,[r['Voc'],r['ohm'],r['W']])
  high=(v+sqrt(v*v-4*R*p))/2
  eq(high,r['V']);eq(p/high,r['I'])
  if v==44 and R==.2:
   # Tightest permitted loop R for both the 40.5 V guard and the 20 A source ceiling.
   vmin=max(40.5,p/20)
   print(k,'44 V, 200 milliohm trace W / V / A, maximum R satisfying both',*(round(a,5)for a in (p,high,p/high,(v-vmin)*vmin/p)))
schedule=[r for r in get('turns')if [r[i]for i in ('motor','case','state','allowance','sets','charger_frac')]==['HG','metered','aged0','1.05','2','0.65']]
assert len(schedule)==4
ends=[0,0];ready=[0,0];minimum=w;actual=0.;room=1
for i,r in enumerate(schedule):
 pair=int(r['pack_pair'])-1
 start=max(ready[pair],actual+25*(i>0));eq(start,r['begin']);assert int(r['first'])==room
 room=int(r['last'])+1
 actual=float(r['end'])
 for j,k in enumerate('UD'):
  wh=float(r['allocation_'+k]);minimum=min(minimum,w-wh)
  if i<2:
   ends[j]=max(ends[j],actual+25)+wh/(48*5*.65)*60
   eq(ends[j],r[k+'_clear'])
 if i<2:ready[pair]=max(ends)+15
assert room==25
eq(actual+30,897.09687756)
print('Attended 24 room example metered, 2 pairs, one charger per rail, minutes incl one delay, minimum remaining above reserve Wh',round(actual+30,2),round(minimum,2))
# This desk schedule does not inherit the light-load penalty. Check that separately.
acc=defaultdict(list)
for i in get('duty'):
 if i['motor']=='HG':acc[i['kg'],i['case'],i['route']].append((float(i['s'])/3600,float(i['loss'])))
for r in get('lightload'):
 share=float(r['share'])
 penalty=sum(h*(max(0,4.8-p*share)+max(0,4.8-p*(1-share)))for h,p in acc[r['mass'],r['case'],r['route']])
 eq(penalty,r['increment']);eq(w-penalty-float(r['original_D']),r['aged0_margin_D'])
 if r['mass']=='133.18964191'and r['case']=='metered'and r['route']=='mixed3':
  print('3h HG L40 arithmetic with loss floor, share, D margin Wh',share,round(float(r['aged0_margin_D']),3))

