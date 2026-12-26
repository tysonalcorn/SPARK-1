"""R52 independent power arithmetic. Standard library, reads EE49 tables only."""
from collections import defaultdict
from csv import DictReader
from math import sqrt
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'EE49/hardware/electrical/ee49'

def read(name):
    with (root / 'tables' / (name+'.csv')).open(encoding='utf-8-sig') as f:
        data = list(DictReader(f))
    assert data and all(r['release']=='0' for r in data)
    return data

def same(a,b,tol=2e-5):
    assert abs(float(a)-float(b)) < tol, (a,b)

# EE49 sparse Figure 2 readings. Integral compared with the reported sample.
volts = {'U':[53,51.6,50.5,48.35,46.4,45.1,44.4,42.3,40.6,37],
         'D':[57,55.5,54.2,51.9,49.8,48.45,47.65,45.35,43.5,39.18]}
ah = {p:[0,1,5,10,15,18,20,25,27,end] for p,end in zip('UD',(29.281,28.584))}
for p in 'UD':
    integral=sum((x1-x0)*(v0+v1)/2 for x0,x1,v0,v1 in zip(ah[p],ah[p][1:],volts[p],volts[p][1:]))
    print(p, 'integrated Wh', round(integral,3))

def source(p,q,env):
    health,loss,R={'service':(.85,.95,.035),'cold':(.75,2.2,.06),'chart':(1,.45,.035)}[env]
    x=q/health
    i=next(i for i,b in enumerate(ah[p][1:]) if x<=b)
    frac=(x-ah[p][i])/(ah[p][i+1]-ah[p][i])
    return volts[p][i]*(1-frac)+volts[p][i+1]*frac-loss,R

def bus(p,q,P,env='service'):
    e,R=source(p,q,env)
    v=(e+sqrt(e*e-4*P*R))/2
    return P/v,v

legs=defaultdict(list)
for r in read('legs'):
    if (r['mode'],r['upper'],float(r['Rph']))==('stress','split95',.24):
        legs[r['tag']+'_'+r['route']+r['legs'],r['condition']].append(r)

# Reconstruct charge deadlines and handling from prior off-times. One independent
# charging slot per island. The final desk leg runs with the drive disabled.
def group(r):
    return tuple(r[k] for k in ('model','sets','gate','effective_A','pause_min','taper_min'))

events=defaultdict(list)
for r in read('queue'):
    events[group(r)].append(r)
for s in read('schedule'):
    key=group(s)
    name,count,gate,rate,pause,taper=key
    count=int(count)
    rate,pause,taper=map(float,(rate,pause,taper))
    seq=events[key]
    free=dict(U=0,D=0)
    available=defaultdict(float)
    end=0
    for i in range(len(seq)//2):
        u,d=seq[2*i:2*i+2]
        kit=i%count
        earliest=end+pause if i else 0
        ready=available[kit]+(pause if count==1 or gate=='before_service' else 0)
        start=max(earliest,ready) if i else 0
        if name!='EE48':
            row=legs[name,'service'][i]
            same(u['Ah'],row['UA'])
            same(d['Ah'],row['DA'])
            end=start+float(row['target_min'])
        else:
            end=float(u['off_at'])
        for c,item in zip('UD',(u,d)):
            same(item['start'],start)
            same(item['off_at'],end)
            later=2*(i+count)+(c=='D')
            needed=later<len(seq) and float(seq[later]['Ah'])>0
            assert int(item['need_later'])==needed
            if needed:
                free[c]=max(free[c],end+pause)
                same(item['charging'],free[c])
                free[c]+=60*float(item['Ah'])/rate+taper
                same(item['recharged'],free[c])
                available[kit]=max(available[kit],free[c])
    same(end,s['elapsed'])
    if name=='G48_desk4' and count==2:
        print('desk4 two sets', gate, rate, 'A', round(end,3),'min')
print(len(events), 'schedules,',sum(map(len,events.values())), 'charge records')

# Independently propagate the rail drops through the peak upper circuit.
def upper(q,env):
    e,R=source('U',q,env)
    lo,hi=e-5,e
    for _ in range(50):
        v=(lo+hi)/2
        i=((242+95)/.82+12.4/.8+129.94871795/.81)/(v-.14)+67.5/(v-.13)+13/v+.015
        if v+i*R<e:
            lo=v
        else:
            hi=v
    return i,v-.14

for r in read('upper'):
    if r['variant']=='L26_95':
        env={1:'chart',.85:'service',.75:'cold'}[float(r['health'])]
        i,v=upper(float(r['drawn']),env)
        same(i,r['I'])
        same(v,r['Vweak'])

mass=read('mass_review')
base=float(mass[0]['kg'])
solid={r['id']:float(r['vol']) for r in read('D49')}
bracket=0
for r in read('bracket_delta'):
    m=solid[r['id']]*(1.4e-6 if r['id'] in ('backing','retaining_fork') else 7.85e-6)
    same(m,r['kg'])
    bracket+=m
for r,extra in zip(mass[1:],[0,1.19,1.19+1.94]):
    same(base+bracket+extra,r['kg'])
print('kg bracket / split rail / split plus SD',round(bracket,6),mass[2]['kg'],mass[3]['kg'])
print('yaw converter clear / sampled',*[sum(int(r[k]) for r in read('yaw_slots')) for k in ('AABB_clear','positions')])
for key in ('G48_mixed31','G48_mixed41'):
    print(key, 'upper Ah',legs[key,'service'][0]['UA'])
for full in (54.6,58.8):
    stored=.010*(62.4**2-full**2)/2
    drop=(base+bracket+1.19)*9.80665*.00635
    print('10 mF at',full,'V: headroom J, fall J, fraction',*(round(x,4) for x in [stored,drop,stored/drop]))

def power(row,ratio=1):
    a,b=(ratio*float(row[k]) for k in ['heavy','other'])
    mech=(a+b)*.06/.0675
    copper=3*float(row['Rphase'])*(a*a+b*b)*(68.4/75)**2
    return 160+(mech/.78+copper)/.85

for r in read('threshold'):
    same(power(r),r['DCW'])
    if (r['model'],float(r['h']),float(r['Rphase']),float(r['drag']),float(r['offset']))==('rigid-bound',6.35,.24,.07,24):
        lip=r
for r in read('reserve'):
    name=r['unit']+'_'+r['route']+r['legs']
    seq=legs[name,r['condition']]
    for which in ('U','D'):
        q=max(float(t[which+'A']) for t in seq)*float(r['depth'])
        same(q,r['upper_need_Ah' if which=='U' else 'drive_need_Ah'])
        if r[which+'amp']:
            i,v=bus('D' if which=='D' and r['unit']=='wide' else 'U',q,float(r['demand_'+which+'W']),r['condition'])
            same(i,r[which+'amp'])
            same(v-(.14 if which=='U' else 0),r[which+'weak_V'])

lim=max(legs['G48_desk4','service'],key=lambda row:float(row['UA']))
headroom=15.6-float(lim['UA'])
print('leg',lim['j'],'remaining Ah',round(headroom,5),'upper bound extra W at 54.6 V',round(headroom*54.6*60/float(lim['target_min']),3))
for name in ('G48_desk4','G48_late6','wide_desk4','wide_late6'):
    p='D' if name.startswith('wide') else 'U'
    m=base+bracket+1.19+(.5 if p=='D' else 0)
    for env in ('service','cold'):
        qU,qD=(max(float(r[k]) for r in legs[name,env]) for k in ('UA','DA'))
        print(name,env,'U Ah, U weakest V at 1.25x, drive A original / adjusted / adjusted 1.25x',
              *(round(t,4) for t in (qU,upper(1.25*qU,env)[1],bus(p,qD,power(lip),env)[0],
                bus(p,qD,power(lip,m/base),env)[0],bus(p,1.25*qD,power(lip,m/base),env)[0])))
