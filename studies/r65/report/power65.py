# SPDX-License-Identifier: MIT
"""Separate supplies, stage duty and supervised-only time accounting. No control outputs."""
from pathlib import Path
from collections import defaultdict
import math,sys,csv
p=Path(sys.argv[1])
def data(n):
 with (p/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def close(x,v):assert abs(x-float(v))<2e-4,(x,v)
def key(r):return r['motor'],r['case'],r['route']
def supply(t):
 return dict(new=1440*.8,aged=1440*.8**2,aged0=1440*.8**2*.85,sample=1355.4*.8**2*.85,cold=1355.4*.9*.8**2*.65)[t]
def q(r,k):return float(r[k])
groups=defaultdict(list)
for r in data('duty'):
 eff=.76 if r['case']=='adverse'else .82
 d=q(r,'mot_W')+q(r,'loss')+27.192+(q(r,'logic')+q(r,'control'))/eff+q(r,'brake_input')
 close(d,r['traction'])
 groups[key(r)].append(r)
def kwh(r):return [q(r,'s')/60]+[q(r,'s')*q(r,k)/3600 for k in ('upper','traction')]
def addrows(a):return [sum(t)for t in zip(*a)]
for r in data('energy'):
 m,c,mode=key(r);g=groups[key(r)]
 t=[kwh(z)for z in g]
 mins,U,D=addrows(t)
 b=supply(r['state']);a=h=time=0
 for sec,x,y in t:
  part=min(1,(b-a)/x,(b-h)/y)
  time+=sec*part;a+=x;h+=y
  if part<1:break
 for x,k in zip([mins,b,U,D,time,b-U,b-D],['minutes','Wh_per_supply','U','D','reached_min','U_margin','D_margin']):close(x,r[k])
 if r['state']=='sample' and m in ['K','HG'] and c in ['target','source']:
  print(m,c,mode,'Wh U/D %0.2f/%0.2f to reserve %0.2f min'%(U,D,time))
 if r['state']=='sample' and m=='K' and c=='source' and mode=='mixed3':
  movement=sum(q(j,'s')*int(j['move']) for j in g)
  gap=movement/3600*(80/.82-5)
  print('moving min',movement/60,'extra over 60 percent on-time min',round(movement/60-.6*mins,2),'Wh over sample even at 5 W brake supply',round(D-gap-b,2))
for z in data('PWMduty'):
 if z['Vhold']=='12' and z['events']=='3' and q(z,'eta')==.9:
  g=groups['K','target',z['route']];power=28 if z['limit']=='smoothed'else 52
  d=sum((q(t,'mot_W')+27.192+(q(t,'control')+24)/.9+((power/.9+2)/.9 if int(t['move'])else 5))*q(t,'s')/3600 for t in g)
  close(d,z['D_Wh'])
  print('Conditional 90 percent conversion',z['route'],z['limit'],'traction',round(d,2),'margin',round(supply('sample')-d,2))
for r in data('bus'):
 v,R=q(r,'OCV'),q(r,'R')
 a=min(19,max(0,(v-41.5)/R));watts=a*(v-R*a)
 close(watts,r['planned_W'])
 if (r['path'],r['T'],r['s'],r['soc'])==('max','0','30','20'):
  print('Stress bus, guard W',round(watts,3))
  for t in groups['K','target','survey']:
   if t['stage']in ('door sill','restart'):
    demand=q(t,'traction');lim=demand/41.5
    print(t['stage'],'W',round(demand,2),'current A at guard',round(lim,2),'headroom mOhm for total sag at 41.5V',round(1000*(v-41.5)/lim,2),'resistance bound including 19 A cap mOhm',round(1000*(v-max(41.5,demand/19))*max(41.5,demand/19)/demand,2))
def schedule(t,legs,n,export_last=True):
 # fixed route with allowed stop at base. Per-leg delay energy bound on both rails, one elapsed delay.
 clock=charger=0;ready=[0]*n;durations=[];first=1
 for size in legs:
  last=first+size-1
  terms=[0]*30
  if size:
   terms[:3]=[1]*3
   for k in [*range(3,13),19,20,22,23,24,25]:terms[k]=size/24
   if first>1:
    terms[3]+=2/24;terms[12]+=2/24;terms[20]+=2/55.5
   elevator=int(first>8)+int(last>8)+sum(first<=f<last for f in [8,16])
   terms[13:19]=[elevator/3]*6
   if last<24:terms[3]+=2/24
   else:terms[26]=1
   terms[29]=1
  if not size or (last==24 and export_last):
   for k in [0,27,28,29]:terms[k]+=1
  tm,u,d=addrows([[w*t0 for t0 in kwh(j)]for w,j in zip(terms,t)])
  durations.append((tm,u+kwh(t[21])[1]+2,d+kwh(t[21])[2]+2))
  first=last+1
 assert first==25
 for i,(tm,*_)in enumerate(durations):
  start=max(clock,ready[i%n]);end=start+tm;clock=end+25
  if i+n<len(durations):
   charger=max(charger,clock)+420;ready[i%n]=charger+15
 return end+30,max(max(u,d)for _,u,d in durations)
for r in data('dispatch'):
 legs=list(map(int,r['legs'].split('/')))
 sets=int(r['sets'])
 tm,m=schedule(groups[r['motor'],r['case'],'survey'],legs,sets)
 close(tm,r['minutes_plus_one_delay']);close(supply(r['state'])-m*q(r,'allowance'),r['worst_margin'])
 if (r['motor'],r['case'],r['state'],r['allowance'])==('K','target','sample','1.05'):
  print('target escorted',legs,'sets',sets,'min',round(tm,2),'remaining Wh',round(supply('sample')-1.05*m,2))
print('recomputed',len(data('dispatch')),'dispatches and',len(data('energy')),'supply cases')
# An extra full isolation and pair change for approved export only. No proof of service feasibility.
t=groups['K','source','survey']
for legs in ([4]*6,[4]*6+[0],[4,4]+[3]*5+[1,0],[4,4]+[2]*8+[0]):
 tm,m=schedule(t,legs,len(legs),legs[-1]!=0)
 print('source',legs,'all precharged min',round(tm,2),'remaining Wh after 5 percent',round(supply('sample')-1.05*m,2))
print('Bounds only. No charging, swapping or operational release.')
