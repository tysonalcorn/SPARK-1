"""R54 independent EE51 table audit, SI units unless indicated. No device interface."""
import csv
from pathlib import Path
from collections import defaultdict
from bisect import bisect_right
from math import sqrt,ceil
root=Path('../EE51/hardware/electrical/ee51/tables')
def table(name):
    with (root/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def near(x,y,eps=1e-5):assert abs(x-float(y))<eps,(x,y)
def group(r):return r['case'],r['mode'],r['route'],int(r['n']),int(r['j'])
legs={group(r)+(r['env'],):r for r in table('energy')}
phases=defaultdict(list)
totals=defaultdict(float)
for t in table('components'):totals[group(t),t['domain']]+=float(t['Wh'])
for key,r in legs.items():
    for k in 'UD':near(totals[key[:-1],k],r[k+'_Wh'])
for t in table('phases'):phases[group(t)].append([float(t[k])for k in ['s','U','D']])
# Both batteries use the same project 13S curve, regardless of island.
Q=[0,1,5,10,15,18,20,25,27,29.281]
V=[53,51.6,50.5,48.35,46.4,45.1,44.4,42.3,40.6,37]
envs={'service':(.85,.95,.035),'cold':(.75,2.2,.060)}
def volts(q):
    i=min(len(Q)-2,bisect_right(Q,q)-1)
    assert 0<=q<=Q[-1]
    return V[i]+(q-Q[i])*(V[i+1]-V[i])/(Q[i+1]-Q[i])
def calc(seq,env,step=60,extra=0):
    cap,bias,R=envs[env]
    q=[0.,0.];clock=0;first=None
    for dur,u,d in seq:
        n=ceil(dur/step)
        for _ in range(n):
            src=[volts(x/cap)-bias for x in q]
            load=[(x+sqrt(x*x-4*R*p))/2 for x,p in zip(src,[u,d+extra])]
            amps=[(x-y)/R for x,y in zip(src,load)]
            if min(load)<39.2 or max(amps)>30:return q,clock,first
            q=[x+i*dur/(3600*n)for x,i in zip(q,amps)]
            clock+=dur/(60*n)
            if first is None and max(q)>15.6:first=clock
    return q,clock,first
for a,seq in phases.items():
    for env in envs:
        q,t,_=calc(seq,env);r=legs[a+(env,)]
        near(q[0],r['UA']);near(q[1],r['DA']);near(t,r['modeled_min'])
        for k,c in enumerate('UD',1):near(sum(x[0]*x[k]/3600 for x in seq),r[c+'_Wh'])
print('Leg energy totals',len(legs),'ordered single-leg integrations',len(phases)*2)
for case,route in [('shared','mixed3'),('shared','mixed4'),('shared','survey'),('trim','mixed4')]:
    k=case,'stress',route,1,1
    for env in envs:
        r=legs[k+(env,)];seq=phases[k]
        q,t,g=calc(seq,env,1)
        print(case,route,env,'EE51 Ah',r['UA'],r['DA'],'1 s Ah/min to end or cutoff',*[round(x,4)for x in q],round(t,3),'first reserve min',None if g is None else round(g,3),'burst V',r['U_burstV'],r['D_burstV'])
        if route=='survey' and env=='service':
            wh=[float(r[c+'_Wh'])for c in 'UD']
            print('Demand Wh, scaled Ah @45 V/52%, bare kg linear',wh,[round(w/23.4,4) for w in wh],round(sum(wh)/117,4))
# Marginal extra D load at a nominally passing optimized four hours.
lo,hi=0.,10.
for _ in range(20):
    x=(lo+hi)/2
    if calc(seq,'service',10,x)[0][1]<15.6:lo=x
    else:hi=x
print('trim service four-hour D incremental W to reserve, 10 s step',round(lo,4))
# Rebuild calendars from leg draws. Each kit prep begins only when both required packs are ready.
timers=table('logistics');unsafe=0
for r in timers:
    model,route,env=r['model'].split('/')
    packs=int(r['sets']);count=4 if route=='desk' else 3
    pause,rate,taper=[float(r[k]) for k in ('pause_min','effective_A','taper_min')]
    elapsed=0;ready=[0]*count;station=[0,0];admit=True
    for idx in range(count):
        a=legs[model,'stress',route,count,idx+1,env]
        admit &= a['U_burst_ok']==a['D_burst_ok']=='1'
        elapsed=max(ready[idx],elapsed)+(pause if idx else 0)+float(a['plan_min'])
        dest=idx+packs
        if dest<count:
            for i,c in enumerate('UD'):
                if i==1 and route=='desk' and dest==3:continue
                station[i]=max(station[i],elapsed+pause)+60*float(a[c+'A'])/rate+taper
                ready[dest]=max(ready[dest],station[i])
    near(elapsed,r['elapsed'])
    unsafe+=int(not admit)
    if model=='lean' and route=='survey' and packs==2:print('lean two pairs',env,rate,'min',round(elapsed,3),'all depth screens',admit)
print('Calendars matching and failing at least one depth test',len(timers),unsafe)
# Independent shared/split pre-protection examples. Recheck stated upper draw at actual bus.
prot=table('protection')
for r in prot:
    v=float(r['V']);i,j=map(float,(r['A1'],r['A2']));hot=r['env']!='typ'
    d=.82 if r['env']=='hotter' else (.88 if hot else .93) if r['arch']=='shared' else (.82 if hot else .90)
    out=v-(i*.00625 if r['arch']=='shared' else .15)
    near(out,r['post_V'])
    near(22.5-i-j,r['margin_to_22A5'])
    k=r['case']
    if k.endswith('D'):P=(395 if k=='offset-D'else 364.11764706)/d+172/(.82 if hot else .9)
    else:P=242/(.82 if hot else .92)+dict(zip(('yaw95-U','full-U','yawfault-U'),(95,196.8,240)))[k]/(.82 if hot else .9)+12.4/.8+129.94871795/.81+67.5+13+.015*v
    near((i+j)*out,P)
print('Protection powers and voltage checks',len(prot))
for power in [242/.82+196.8/.82+12.4/.8+129.94871795/.81+67.5+13+.015*40,395/.88+172/.82]:
    post=(40+sqrt(1600-.025*power))/2
    print('at 40 V pre, W/A/post V, headroom to 20 A at pre 40 in W',*[round(x,5) for x in [power,power/post,post,20*(40-.00625*20)-power]])
    for env,(h,s,R)in envs.items():
        lo,hi=0,15.6
        for _ in range(30):
            q=(lo+hi)/2
            if volts(1.25*q/h)-s>=40+(R+.00625)*power/40:lo=q
            else:hi=q
        print('max dispatch Ah at 40 V post, same simultaneous load',env,round(lo,4))
print('yaw headroom ms',.00093*(52.8**2-50**2)/2/196.8*1000,'split axle short W',230-216)


short=[]
left=10800
for sec,u,d in phases['shared','stress','mixed4',1,1]:
    h=min(sec,left)
    if h>0:short.append((h,u,d))
    left-=h
a,b,c=calc(short,'service',1)
print('First 180 min of shared four-hour stress profile, upper and drive Ah, first limit min',*[round(x,4)for x in a],round(c,4))
