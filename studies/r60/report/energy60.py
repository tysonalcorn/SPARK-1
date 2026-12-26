"""R60 independent EE58 cold dispatch audit. Input is the tables directory. Offline only."""
import sys, csv
from math import ceil,sqrt
from pathlib import Path
from functools import lru_cache
from itertools import combinations
from bisect import bisect_right
def rows(name):
    return list(csv.DictReader((Path(sys.argv[1])/(name+'.csv')).open()))
E={int(r['i']):(float(r['s']),float(r['U']),float(r['D'])) for r in rows('event') if r['route']=='survey' and r['variant']=='frozen'}
assert len(E)==30
# EE58 cold 75% state mapping, total offset 2.2 V. Start phase already includes a release pulse.
# Inherited L35 motor at 80 C, efficiency 0.65, overlap at upper pickup. No credit for a replacement head.
knots=[0,1,5,10,15,18,20,25,27,29.281]
V=[53,51.6,50.5,48.35,46.4,45.1,44.4,42.3,40.6,37.]
def terminal(q,p):
    n=q/.75
    i=bisect_right(knots,n)-1
    if i>=len(V)-1:return 0.
    e=V[i]-2.2+(V[i+1]-V[i])*(n-knots[i])/(knots[i+1]-knots[i])
    return .5*(e+sqrt(e*e-4*.08625*p))
peak=(673.1593117511,max(d for _,u,d in E.values()))
def draw(events,rail,extra=0,limit=True):
    q=wall=0.
    mn=100.
    for secs,u,d in events:
        if rail and not d:continue
        p=(d if rail else u)+extra
        n=ceil(secs/5)
        dt=secs/n
        for _ in range(n):
            v=terminal(q,p)
            if v<39.2 or p>v*40:return (False,q,0.,wall/60)
            q+=p*dt/(3600*v)
            if limit and q>15.6:return (False,q,mn,wall/60)
            wall+=dt
        # Peak envelope is constant per phase and voltage decreases monotonically.
        w=peak[rail]+extra if d else p
        h=terminal(q,w)
        mn=min(mn,h,v)
        if limit and (mn<40.5 or 20*h<w):return (False,q,mn,wall/60)
    return (q<=15.6 and mn>=40.5,q,mn,wall/60)
def floor(room):return (room-1)//8
def trip(a,b,base,side,profile):
    # a rooms finished, b included. The same 30-minute unexpected delay is placed
    # on each individual leg in turn. Counts here are separate worst legs, never accumulated.
    events=[]
    def add(index,frac=1,standard=True,desk=False):
        sec,u,d=E[index]
        # EE58 credits continuous upper power through isolation. Desk start has no second pickup in that sequence.
        if desk and index==0:u-=(101.86335481649-18.72609991453)*.14/(.84*sec)
        if standard and index in (11,12,19,20,28):
            frac*=dict(frozen=1.,goal=.8 if index in (11,19)else .75,ambitious=.5)[profile]
        events.append((sec*frac,u,0. if desk else d))
    def lift(x,y):
        if x!=y:
            for i in range(13,19):add(i,1/3)
    for i in range(3):add(i)
    if a:
        lift(0 if base else floor(a),floor(a+1))
        add(3,side/24)
        add(12,2/24,False)
        add(20,2/55.5,False)
    add(21)
    for r in range(a+1,b+1):
        if r>a+1:lift(floor(r-1),floor(r))
        for i in (*range(3,13),19,20,22,23,24,25):add(i,1/24)
    if b==24:
        lift(2,0)
        add(26)
    else:
        add(3,side/24)
        if base:lift(floor(b),0)
    add(29)
    if b==24:
        for i in (0,27,28,29):add(i,desk=True)
    return tuple(events)
@lru_cache(None)
def screen(a,b,base,side,profile):
    leg=trip(a,b,base,side,profile)
    return all(draw(leg,r)[0] for r in (0,1))
for which in ('mobile','base'):
    for side in (2,8):
        for profile in ('frozen','goal','ambitious'):
            pos=[]
            for a,b in combinations(range(1,24),2):
                if all(screen(i,j,which=='base',side,profile) for i,j in ((0,a),(a,b),(b,24))):
                    pos.append((a,b-a,24-b))
            old=next(r for r in rows('trade') if (r['support'],r['side'],r['variant'])==(which,str(side),profile))
            sampled=sum(6<=a<=11 and 5<=b<=11 and 4<=c<=10 for a,b,c in pos)
            assert sampled==int(old['ok']),(pos,sampled,old)
            print(which,side,profile,'sampled',str(sampled)+'/33','all',str(len(pos))+'/253',pos if len(pos)<4 else '')
def margin(legs,k):
    lo,hi=0.,100.
    for _ in range(18):
        p=(lo+hi)/2
        if all(draw(x,k,p)[0]for x in legs):lo=p
        else:hi=p
    return lo
for ends,base,profile in [((0,7,14,20,24),True,'frozen'),((0,9,18,24),False,'goal')]:
    legs=[trip(i,j,base,2,profile)for i,j in zip(ends,ends[1:])]
    print('base'if base else'mobile',profile,'added continuous DC including pulse, W per rail independently')
    for k in (0,1):
        r=[draw(ev,k)for ev in legs]
        assert all(z[0] for z in r)
        print('UD'[k],'leg Ah',[round(z[1],5)for z in r],'V low',round(min(z[2]for z in r),5),'allow',round(margin(legs,k),3))
    print('if incremental 56 W drive during non-desk events, passing legs',sum(draw(ev,1,56)[0]for ev in legs),'/',len(legs))
    if base:
        for l,ev in enumerate(legs,1):
            rec=next(r for r in rows('legs') if (r['load'],r['layout'],r['support'],r['one_way'],r['variant'],r['leg'],r['delay_min'])==('sink_adverse','7-7-6-4','base','2','frozen',str(l),'30'))
            for k,c in enumerate('UD'):
                _,q,v,_=draw(ev,k)
                assert abs(q-float(rec[c]))<2e-6 and abs(v-float(rec[c+'end']))<2e-6
# Independently time first barrier using the continuous itinerary at source step resolution.
trip0=tuple(E[i]for i in range(30))
vals=[]
for k in (0,1):
    q=t=0.; hit={}
    for s,u,d in trip0:
        n=ceil(s/5);p=[u,d][k]
        for j in range(n):
            v=terminal(q,p)
            if v<39.2:break
            q+=p/v*s/n/3600
            if terminal(q,peak[k])<40.5:hit.setdefault('guard',t/60)
            if q>15.6:hit.setdefault('reserve',t/60)
            t+=s/n
        if len(hit)==2 or v<39.2:break
    vals.append(hit)
print('continuous minutes at start of first failing interval',[(k,round(min(r.get(k,1e6)for r in vals),5))for k in ('guard','reserve')])

