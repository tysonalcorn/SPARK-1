"""G57B arm-side wheel with lost primary but independent torque at the same contact.
No actuator interface. Inputs from G57/results. Conditions assume freely modulated remaining tires.
"""
import csv, math, itertools, sys
from pathlib import Path
p=Path(sys.argv[1])
def table(k):
    return list(csv.DictReader((p/(k+'.csv')).open()))
r=next(i for i in table('mass') if i['scenario']=='EE58_plus2')
m,x,y,z,mb,xb,zb=(float(r[u])for u in ('kg','x','y','z','beam','rx','rz'))
wheelbase=374
def envelope(slope,mu,ag,retained=1.):
    w=m*9.80665/math.hypot(1,slope)
    total=w*slope+m*9.80665*ag
    candidates=[]
    for dx,dy,tau in itertools.product((-24,0,24),(-24,0,24),(-2,0,2)):
        left=(236+y+dy)/472
        want=total*(1-left)
        # Resolve vertical loads about rear axle and the left pivot.
        front=(w*(x+dx+198)+total*z)/wheelbase
        lf=((w*(xb+45)+total*(zb-47))*mb/m+47*total*left+1000*tau+153*w*left)/wheelbase
        rf=front-lf
        rb=(1-left)*w-rf
        lb=left*w-lf
        assert max(lf,lb,rf,rb)*.6*.075<34
        assert .6*w*left>=1.5*total*left
        low=.075*max(0,want-mu*retained*rb/1.5)
        high=.075*min(want,mu*rf/1.5)
        candidates.append((low,high,int(min(lf,lb,rf,rb)>5)))
    return max(a for a,b,o in candidates),min(b for a,b,o in candidates),sum(o and a<=b+1e-9 for a,b,o in candidates)
for r in table('torque_window'):
    t=(float(r['grade']),float(r['muR']),float(r['g']))
    a,b,n=envelope(*t)
    assert n==int(r['control']) and max(abs(a-float(r['lo'])),abs(b-float(r['hi'])))<1e-6,(r,a,b,n)
print('18 independent intervals matched, each over 27 poses')
for slope in (0.,.02,.05):
    a,b,n=envelope(slope,.2,.05)
    print('grade',slope,'common applied bounds Nm',round(a,5),round(b,5),'controllable poses',n,'midpoint error budget percent',round(100*(b-a)/(b+a),3) if a<=b else 'none')
# Additional loss of rear-right longitudinal grip only, no change in normal force.
# Solve first intersection of the maximum lower bound with the minimum upper bound.
l,h=0.,1.
for _ in range(48):
    m0=(l+h)/2
    a,b,_=envelope(.02,.2,.05,m0)
    if a>b:l=m0
    else:h=m0
print('minimum effective rear-right mu for common RF at 2% (RF 0.20)',round(.2*h,5))
for v in (.2,.18,.16):
    a,b,n=envelope(.02,.2,.05,v/.2)
    print('rear mu',v,'common range width Nm',round(b-a,5),'individually feasible',n)

