"""Concurrent payload stress test. No additional travel seconds or base loads."""
from pathlib import Path
from math import sqrt
import itertools, csv, sys
src, target = map(Path, sys.argv[1:])
rows = list(csv.DictReader((src/'phase.csv').open()))
assert len(rows)==56 and set(x['profile'] for x in rows)=={'combined','high'}
def trip(p, leg=None, k=None, first=None):
    s=[(x['phase'],float(x['seconds']),float(x['load_W'])) for x in rows if x['profile']==p]
    if leg is None:
        return s
    rev=k if leg==1 else 6-k
    m=1 if p=='high' else .4
    d=2*(12+rev)
    t=[180,300 if leg==1 else 420,480,720,30*d,5*d+80,(4726.852/60-2)*d,d*2,18*d,
       1800*m,1800*(1-m),720,4*(60-730/60),4*(730/60-2),8,80,1320,rev*180*m,
       rev*180*(1-m),(d+4+12+rev+2+8+2)*30,1800*(first if leg==1 else 1-first),
       120,240,120,480,300,2885.86152*(leg==2),120]
    return [(x,u,w)for (x,s0,w),u in zip(s,t,strict=True)]
def calc(s,extra,moving,arm_fraction,r):
    w=dict((x,v)for x,t,v in s)
    output=[]
    for name,t,v in s:
        if name in ('moving scan','moving revisit') and moving:
            v=w['stationary scan']
        f=arm_fraction if name in ('door path','door sill') else 0
        for fraction,watts in [(f,w['door contact']),(1-f,v)]:
            seconds=t*fraction
            if not seconds: continue
            a=41
            current=2*(watts+extra)/(a+sqrt(a*a-4*r*(watts+extra)))
            output.append((seconds,42*current*seconds/3600,a-r*current,current))
    return sum(y[0]for y in output)/60,sum(y[1]for y in output),min(y[2]for y in output),max(y[3]for y in output)
out=[]
for p,extra,scan,frac,R in itertools.product(('combined','high'),(0,10),(0,1),(0,.25,.5,1),(.15,.35)):
    args=(extra,scan,frac,R)
    minutes,wh,floor,amps=calc(trip(p),*args)
    legs=[]
    for k,first in itertools.product(range(7),(0,1)):
        pair=[calc(trip(p,leg,k,first),*args) for leg in (1,2)]
        assert abs(sum(l[0]for l in pair)-534.211892)<1e-5
        legs.append(max(l[1]for l in pair))
    assert abs(minutes-469.3785587)<1e-5
    out.append(dict(profile=p,extra_W=extra,moving_scan_uplift=scan,door_fraction=frac,R=R,
        minutes=minutes,payload_Wh=wh,loaded_V=floor,peak_A=amps,N50_margin=1440-wh,N60_margin=1728-wh,
        N60_margin65=1497.6-wh,capacity_required75=wh/.60,attended_N40_14_cases_ok_energy=sum(l<=1152 for l in legs),
        attended_N40_min_margin=1152-max(legs),release=0))
target.mkdir(exist_ok=True,parents=True)
with (target/'overlap.csv').open('w',newline='')as f:
    w=csv.DictWriter(f,list(out[0]),lineterminator='\n')
    w.writeheader()
    for r in out:w.writerow({k:round(v,7) if type(v)==float else v for k,v in r.items()})
