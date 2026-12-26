"""Independent R55 EE52 replay. Numerical studies only. Python 3.12 standard library."""
from math import cos,sin,radians,sqrt,ceil,pi
from pathlib import Path
from itertools import product,combinations
from bisect import bisect_right
from collections import defaultdict
import csv
T=Path('../EE52/hardware/electrical/ee52/tables')
def rows(n):return list(csv.DictReader((T/(n+'.csv')).open()))
def close(a,b,tol=2e-5):assert abs(a-float(b))<tol,(a,b)
def match(r):return tuple(r[k]for k in ('case','mode','route','n','j'))
volts=[53,51.6,50.5,48.35,46.4,45.1,44.4,42.3,40.6,37]
depth=[0,1,5,10,15,18,20,25,27,29.281]
def curve(q):
 if q>depth[-1]:return 0
 n=min(len(depth)-2,bisect_right(depth,q)-1)
 return volts[n]+(volts[n+1]-volts[n])*(q-depth[n])/(depth[n+1]-depth[n])
def rail(ah,w,cold,extra=0):
 v,r=(curve(ah/.75)-2.2,.060)if cold else(curve(ah/.85)-.95,.035)
 r+=extra
 if v<=0 or v*v<4*r*w:return 0,0
 b=.5*(v+sqrt(v*v-4*r*w))
 return b,w/b
def compute(seq,cold,step=5,uadd=0,dadd=0):
 q=[0.,0.]; dur=0; first=None
 for seconds,u,d in seq:
  n=ceil(seconds/step)
  if n<=0:continue
  dt=seconds/n
  for _ in range(n):
   a,b=rail(q[0],u+uadd,cold),rail(q[1],d+dadd,cold)
   if min(a[0],b[0])<39.2 or max(a[1],b[1])>30:return q,dur/60,first,False
   for j,v in enumerate((a,b)):
    dq=dt*v[1]/3600
    if q[j]+dq>15.6 and first==None:first=(dur+(15.6-q[j])*3600/v[1])/60
    q[j]+=dq
   dur+=dt
 return q,dur/60,first,True
# The frozen study uses the L28 torque motor, not the L29 joint.
P24=(1.5*2.175008*(1.65/.5769)**2+1.65*pi/30)/.85+7.344+18+83.4/.85
Ubase=242/.82+129.94871795/.81+67.5+13+.9
peaks=Ubase+P24/.82,112/.82+395/.88
print('L28 pickup W, nominal U/D bursts W',round(P24,3),*[round(x,3)for x in peaks])
S=defaultdict(list)
for r in rows('stages'):
 if r['mode']=='stress'and r['case'] in ('future','economy','economyRear'):S[match(r)].append(tuple(float(r[k])for k in ('s','U_W','D_W')))
A={match(r)+(r['env'],):r for r in rows('energy')}
B={match(r)+(r['env'],):r for r in rows('gate')}
def key(route,n=1,j=1,c='future'):return c,'stress',route,str(n),str(j)
checks=0
for k,seq in S.items():
 for env in ['service','cold']:
  cold=env=='cold';a=A[k+(env,)];b=B[k+(env,)]
  for i,s in enumerate('UD'):close(sum(x[0]*x[i+1]/3600 for x in seq),a[s+'Wh'])
  q,mins,first,full=compute(seq,cold)
  close(mins,a['simulated'],.085)
  for x,s in zip(q,'UD'):close(x,a[s+'Ah'],.001)
  assert full==bool(int(a['full']))
  if k[0]=='future' and full:
   for i,s in enumerate('UD'):
    v,amps=rail(q[i]*1.25,peaks[i]if float(a[s+'Wh'])>0 else 0,cold,.01625)
    close(v,b[s+'loadV'],.002);close(amps,b[s+'loadA'],.002)
  checks+=1
print('Leg replays including cold and interrupted',checks)
for k in [key('mixed3'),key('mixed4'),key('mixed4',c='economy'),key('mixed4',c='economyRear'),key('survey'),key('desk',4,3)]:
 q,t,r,ok=compute(S[k],False,1)
 print(k[0],k[2],k[-1],'U,D Ah, minutes modeled, reserve time min (0 = not reached)', *[round(x,4)for x in (*q,t,r or 0)],'full time integrated without curve cutoff',ok)
q=compute(S[key('mixed3')],True,1)[0][0]
v0=curve(q*1.25/.75)-2.2;v,i=rail(1.25*q,peaks[0],True,.01625)
print('Cold mixed3 U, 1 s replay. V, A, allowable mOhm outside pack at 40 V, W reduction needed at held depth',round(v,4),round(i,4),round(1000*((v0-40)*40/peaks[0]-.06),3),round(peaks[0]-40*(v0-40)/.07625,3))
# Probe the last field block with an additional uncharged wait just before isolation.
s=S[key('desk',4,3)]
for kind,pU,pD in [('idle',139.27691,94.20537),('active hold',344.87834,94.20537)]:
 lo,hi=0.,2400.
 for _ in range(14):
  m=(lo+hi)*.5
  q,t,r,ok=compute(s[:-1]+[(m,pU,pD)]+s[-1:],False)
  if ok and max(q)<=15.6:lo=m
  else:hi=m
 print('Desk leg 3 additional wait at',kind,'to Ah reserve min',round(lo/60,3))
# Recompute elapsed time for attended 3-field-leg plus U-only desk schedules.
legs=[A[key('desk',4,j)+('service',)]for j in range(1,5)]
for num in (1,2,3):
 windows=[]
 for change,taper,rate in product((30,45),(30,60),(3,3.75)):
  time=0;free=dict(U=0,D=0);ready=defaultdict(float)
  for n,a in enumerate(legs):
   if n:time=max(time,*[ready[n%num,j]for j in 'UD' if float(a[j+'Wh'])>0])+change
   time+=float(a['planned'])
   if n+num>=4:continue
   for j in 'UD':
    if float(legs[n+num][j+'Wh']):
     free[j]=max(time+change,free[j])+float(a[j+'Ah'])*60/rate+taper
     ready[n%num,j]=free[j]
  windows.append(time)
 r=next(x for x in rows('windows')if x['route']=='desk'and int(x['sets'])==num and x['case']=='future'and x['env']=='service')
 close(min(windows),r['from_min']);close(max(windows),r['to_min'])
 print('Desk, pairs',num,'window minutes',round(min(windows),1),round(max(windows),1))

# Extremal normal loads via oriented-area barycentrics on every possible support triangle.
def cross(p,q,t):return (p[0]-t[0])*(q[1]-t[1])-(p[1]-t[1])*(q[0]-t[0])
def limits(c,points):
 for tri in combinations(range(4),3):
  a,b,d=(points[x] for x in tri)
  t=cross(a,b,d)
  ns=[cross(b,d,c)/t,cross(d,a,c)/t,cross(a,b,c)/t]
  if min(ns)>=-1e-8:yield [ns[tri.index(i)] if i in tri else 0 for i in (0,1)]
def unit(x):return (cos(radians(x)),sin(radians(x)))
pairs=[];mu=[];equal=[]
for m in rows('mass'):
 if m['variant']!='future' or m['rear']!='swivel' or m['case']not in ('margin','park_test'):continue
 mg=float(m['kg'])*9.80665
 for dx,dy,u,v in product((0,-24,24),(0,-24,24),range(0,360,90),range(0,360,90)):
  rear=[(-202-30*x,a-30*y)for (x,y),a in [(unit(u),197.5),(unit(v),-197.5)]]
  f=list(limits((float(m['x'])+dx,float(m['y'])+dy),[(176,236),(176,-236),*rear]))
  least=min(sum(x)for x in f)
  def arm(r):
   h=r+6.35-sqrt(r*r-(31.75/2)**2)
   return sqrt(h*(2*r-h)),r-h
  push=arm(37.5)
  force=((1-least)*push[0]/push[1]+.07)
  mu.append(force/least)
  equal.append(.07*mg*1.5*force/2)
  pairs.extend([(1.5*mg*(p*arm(70)[0]/1000+.0049),1.5*mg*q*arm(70)[0]/1000)for x in f for p,q in (x,x[::-1])])
def motor(q,r):
 f=.65*.0884*7360/247
 c=3*.24*(q*q+r*r)/f**2
 m=(q+r)*.06/.07/.65
 return (c+m)/.90,max(q,r)/f,c,m
assert len(mu)==1152
print('Combined 6.35 lip + 31.75 gap. Rear friction demand range without / with 1.5 load factor',round(min(mu),4),round(max(mu),4),round(min(mu)*1.5,4),round(max(mu)*1.5,4))
print('Cases meeting 0.60 without / with factor',sum(x<=.6 for x in mu),sum(1.5*x<=.6 for x in mu))
for loc,tq in [('front',max(pairs,key=lambda t:motor(*t)[0])),('rear_share',(max(equal),)*2),('rear_one',(max(equal)*2,0))]:
 p,i,cu,m=motor(*tq)
 r=next(t for t in rows('wheels') if t['when']==loc and t['motor_W']=='754' and t['gap']=='31.75' and t['eta']=='0.65' and t['Rphase']=='0.24')
 close(p,r['dc_out']);close(i,r['peak_force_Arms'])
 railW=112/.82+p/.88
 vout=(40.15+sqrt(40.15**2-4*.01625*railW))/2
 print(loc,'worst DC W, Arms, loaded V at 40.15 V plus 16.25 mOhm external path',round(p,3),round(i,3),round(vout,3))
 print('Required min gear efficiency for 20.4 Arms at fixed torque; Rphase limit at .65 efficiency, 460.8 W; speed cap at same phase current mm/s',round(.65*i/20.4,4),round(.24*(.90*460.8-m)/cu,5),round(max(0.,60*(.90*460.8-cu)/m),3))

