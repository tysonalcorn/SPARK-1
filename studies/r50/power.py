"""Offline R50 battery cross-check, standard library. Run python3 -B power.py."""
from pathlib import Path
import csv, math, hashlib
from collections import defaultdict,Counter
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
e=root/'EE47/hardware/electrical/ee47'
s=root/'S46/studies/s46'
def data(name,d=e/'tables'):
    with (d/(name+'.csv')).open(newline='') as f: return list(csv.DictReader(f))
def check(row,**fields):
    for k,v in fields.items():
        if abs(float(row[k])-v)>2e-5: raise ValueError((k,v,row))
for f,h in [('ledger','4ed4b7d0180bdb5dc673fa820cbbed868c2a45ea6250b3a843997a045cc4c3be'),
            ('phase','f7e23f2c74ca9d47084c4b2597f606c32440a25123f4160d6b050ebece38bf86')]:
    assert hashlib.sha256((e/'inputs'/(f+'.csv')).read_bytes()).hexdigest()==h
@lru_cache(None)
def amps(p,E=42,R=.15):
    lo,hi=0,(E-.2)/(2*R)
    if p>hi**2*R: return None
    for _ in range(54):
        i=(lo+hi)/2
        if i*(E-.2-R*i)<p: lo=i
        else: hi=i
    return i

# Recompute stationary motor-off converter input. Moving yaw heat already included in ledger.
phase={(r['profile'],r['phase'],r['yaw']):r for r in data('phase',e/'inputs')}
duty=defaultdict(list)
for a,b in zip(data('ledger',e/'inputs'),data('stages'),strict=True):
    mode=a['profile'].split('-')[0]
    q=phase[mode,a['stage'],a['yaw']]
    P=float(a['upper_W'])
    if int(a['yaw']): P+=14/.8
    else:
        w=2+float(q['arm_W'])
        if mode=='stress': new=max(w+9,w/.82)
        elif w<46.08: new=w+46.08/7
        else:
            j=w/46.08-1
            lo=int(j)
            eff=[.875,.915,.925,.935,.9375,.94]
            new=w/(eff[lo]+(j-lo)*(eff[lo+1]-eff[lo]))
        P+=new-float(q['AM_in'])
    time=float(a['s'])/3600
    motor=float(a['drive_W'])
    check(b,U_W=P,D_W=motor,s=time*3600)
    duty[mode,a['route'],int(a['legs']),int(a['leg'])].append((time,P,motor,a['stage']))
def leg(key,V,R,g,coil=0,ug=None,uv=42):
    u=d=peak=0
    for h,p,m,k in duty[key]:
        u+=h*amps(p+(g if ug is None else ug),uv)
        i=amps(m+g+(4*coil/.85 if m>=85 else 0),V,R)
        d+=h*i
        peak=max(peak,i)
    return u,d,V-.2-R*peak,peak
print('reconstructed',sum(map(len,duty.values())),'stages',len(duty),'legs')
for r in data('D_energy'):
    key=(r['demand'],r['route'],int(r['n']),int(r['j']))
    V,R,g,c=map(float,[r['OC'],r['R'],r['growth'],r['extra_wheel_coil']])
    u,d,v,i=leg(key,V,R,g,c)
    check(r,U_H20_Ah=u,D_Ah=d,min_drive_V=v,D_Amax=i,D_margin_9Ah=5.4-d,D_margin_7Ah=4.2-d)
weak=Counter()
for r in data('D_decision'):
    V,R,g,c=map(float,[r['OC'],r['R'],r['growth'],r['extra_wheel_coil']])
    seq=[leg((r['demand'],r['route'],int(r['n']),j+1),V,R,g,c) for j in range(int(r['n']))]
    u,d,v,i=zip(*seq)
    cap=max(u)<=12 and max(d)<=5.4
    ok=min(v)>=40 and max(i)<=15
    check(r,coupled_energy_only=cap,drive_bus_and_A=ok,single_module_charge_minutes_lower_bound=max(d)*60/2.25)
    if ok and V/4-.5-.1*max(i)<10: weak['also meets Ah' if cap else 'fails Ah']+=1
print('D aggregate V/I passes failing weak 10 V witness',dict(weak))
for route in ('mixed3','mixed4','survey'):
    key=('warm',route,1,1)
    print(route,'D traction Ah +3 W total / +3 W each wheel:',*[round(leg(key,48,.44,g,ug=3)[1],4) for g in [3,12]])
for n in [3,6]:
    p='warm' if n==3 else 'stress'
    legs=[leg((p,'late',n,j+1),48,.44,3) for j in range(n)]
    u,d,*_=zip(*legs)
    print('D',n,p,'late maxima',round(max(u),3),round(max(d),3))
# Independent second H20, not a LIC1290 alternative in the same configuration.
for r in data('energy',s/'traction'):
    n=int(r['starts'])
    seq=[leg((r['mode'],r['route'],n,j+1),float(r['assumed_V']),.15,float(r['growth_W']),uv=float(r['assumed_V'])) for j in range(n)]
    u,d,*_=zip(*seq)
    check(r,worst_upper_Ah=max(u),worst_drive_Ah=max(d))
print('S46 separate H20 rows',len(data('energy',s/'traction')))
for row in data('upper'):
    V,R,C=[float(row[k]) for k in ['OC','R','coil']]
    y=45.0836531 if row['load']=='warm' else 75.9439833
    def current(v):
        return ((float(row['arm'])+2+y)/.82+(129.94871795+C)/.81)/v+67.5/(v+.01)+13/(v+.14)+.015
    lo,hi=22,V
    for _ in range(48):
        v=(lo+hi)/2
        if v+.34+R*current(v)>V: hi=v
        else: lo=v
    check(row,weak_V=v,A=current(v),required_OC=40.34+R*current(40))
    if V==42 and R==.15 and C==14: print(row['load'],'upper V/A',round(v,4),round(current(v),4))
passed=Counter()
for row in data('drive'):
    case=row['case']
    P=(2800/float(row['eta'])+float(row['total_aux']))/(2 if case=='C' else 1)
    R,V=float(row['R']),float(row['oc'])
    I=amps(P,V,R)
    ok=False
    if I is not None:
        v=V-.2-R*I
        check(row,line_A=I,bus_V=v)
        ok=(v>=44.8 and I<=100) if case=='B' else (v>=40 and I<=40 and P<=2000)
        if ok and case=='B' and I<=45: passed['B recommended']+=1
    check(row,VI_only=ok)
    passed[case]+=ok
print('Full rating V/I only passes of 60 per case',dict(passed))

# A stress: relocate a single review/export block and repeat start/isolate.
x=[]
for j in (1,2,3,4):
    h=u=d=0
    for dt,p,m,stage in duty['stress','late',3,min(j,3)]:
        moved=stage in ('review','authorized export')
        if j<=3: d+=dt*amps(m+10+(56/.85 if m>=85 else 0))
        if j==3 and moved or j==4 and not (moved or stage in ('start','isolate')): continue
        u+=dt*amps(p+10)
        h+=dt*60
    x.append((h,u,d))
t=0
free=[0,0]
for j,(h,u,d) in enumerate(x):
    t+=h
    if j!=3:
        t=max(free[(j+1)%2],t)+30
        free[j%2]=t+max(u,d)*60/3.75+30
for r in data('desk'):
    if (r['case'],r['mode'],r['Uoc'])==('A','stress','42'):
        h,u,d=x[int(r['stage'])-1]
        check(r,U_Ah=u,D_bound_Ah=d,minutes=h,two_sets_min=t)
print('A stress field plus attended desk max Ah, elapsed minutes',round(max(max(a,b) for _,a,b in x),4),round(t,3))

