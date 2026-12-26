"""R56 EE53 dispatch comparison. Offline, Python 3. No hardware interface."""
from pathlib import Path
from math import sqrt,ceil
from itertools import combinations,product
from csv import DictReader
from hashlib import sha256
root=Path('../EE53/hardware/electrical/ee53/tables')
def read(name):
    with (root/(name+'.csv')).open() as f:return list(DictReader(f))
def close(a,b,t=.001):assert abs(a-float(b))<t,(a,b)
# Numerical extract only. EE53 stages.csv ordered stress rows with n=1. Seconds, U watts, D watts.
samples=[
[(180.0, 247.76235906, 94.04487805), (43.2, 232.21277144, 94.04487805), (496.8, 163.14217244, 94.04487805), (2700.0, 163.14217244, 258.99486789), (144.0, 403.9829044, 94.04487805), (216.0, 342.53432293, 94.04487805), (720.0, 342.53432293, 258.99486789), (120.0, 232.12783511, 318.81585384), (240.0, 163.14217244, 318.81585384), (1800.0, 244.58965056, 258.99486789), (720.0, 163.14217244, 94.04487805), (54.0, 403.95121019, 94.04487805), (126.0, 342.53432293, 94.04487805), (540.0, 333.21889327, 412.22903754), (1740.0, 139.06030318, 94.04487805), (540.0, 163.14217244, 258.99486789), (300.0, 154.43530318, 45.26439024), (120.0, 139.06030318, 45.26439024)],
[(180.0, 247.76235906, 94.04487805), (43.2, 232.21277144, 94.04487805), (496.8, 134.00594916, 94.04487805), (2700.0, 128.83003305, 258.99486789), (144.0, 403.9829044, 94.04487805), (216.0, 342.53432293, 94.04487805), (720.0, 342.53432293, 258.99486789), (120.0, 232.12783511, 318.81585384), (240.0, 163.14217244, 318.81585384), (1800.0, 214.7961004, 258.99486789), (720.0, 132.03960848, 94.04487805), (54.0, 403.95121019, 94.04487805), (126.0, 342.53432293, 94.04487805), (540.0, 333.21889327, 412.22903754), (1740.0, 105.39209115, 94.04487805), (540.0, 133.4985064, 258.99486789), (300.0, 129.46011049, 45.26439024), (120.0, 139.06030318, 45.26439024)],
[(180.0, 247.76235906, 94.04487805), (57.6, 232.13693646, 94.04487805), (662.4, 163.14217244, 94.04487805), (3600.0, 163.14217244, 258.99486789), (192.0, 403.9829044, 94.04487805), (288.0, 342.53432293, 94.04487805), (960.0, 342.53432293, 258.99486789), (160.0, 232.15513841, 318.81585384), (320.0, 163.14217244, 318.81585384), (2400.0, 244.58965056, 258.99486789), (960.0, 163.14217244, 94.04487805), (72.0, 404.07798424, 94.04487805), (168.0, 342.53432293, 94.04487805), (720.0, 333.21889327, 412.22903754), (2520.0, 139.06030318, 94.04487805), (720.0, 163.14217244, 258.99486789), (300.0, 154.43530318, 45.26439024), (120.0, 139.06030318, 45.26439024)],
[(180.0, 247.76235906, 94.04487805), (24.0, 232.45532832, 94.04487805), (276.0, 163.14217244, 94.04487805), (1440.0, 163.14217244, 258.99486789), (720.0, 403.92585449, 94.04487805), (1080.0, 342.53432293, 94.04487805), (420.0, 342.53432293, 94.04487805), (4606.852, 342.53432293, 258.99486789), (120.0, 342.53432293, 592.41439445), (360.0, 232.12783511, 318.81585384), (720.0, 163.14217244, 318.81585384), (3600.0, 244.58965056, 258.99486789), (1440.0, 163.14217244, 94.04487805), (287.0, 163.14217244, 258.99486789), (61.0, 163.14217244, 258.99486789), (12.0, 163.14217244, 592.41439445), (36.0, 404.07798424, 94.04487805), (84.0, 342.53432293, 94.04487805), (1980.0, 163.14217244, 94.04487805), (1080.0, 244.58965056, 258.99486789), (3330.0, 333.21889327, 412.22903754), (1800.0, 139.06030318, 94.04487805), (72.0, 404.07798424, 94.04487805), (108.0, 342.53432293, 94.04487805), (360.0, 163.14217244, 94.04487805), (180.0, 163.14217244, 258.99486789), (480.0, 163.14217244, 258.99486789), (300.0, 139.06030318, 45.26439024), (2885.86152, 154.43530318, 45.26439024), (120.0, 139.06030318, 45.26439024)]
]
labels=[('wired','mixed3'),('wiredLatch','mixed3'),('wired','mixed4'),('wired','survey')]
if (root/'stages.csv').is_file():
    assert sha256((root/'stages.csv').read_bytes()).hexdigest()=='b679bd579befa4793357c7dc9632fdc2244f4d1095c8b933b9d43966146a7d08'
    for (case,name),seq in zip(labels,samples):
        assert seq==[tuple(float(r[k]) for k in ('s','U_W','D_W')) for r in read('stages') if (r['case'],r['mode'],r['route'],r['n'])==(case,'stress',name,'1')]
def one(file,**filters):
    row,=[x for x in read(file) if all(x[k]==v for k,v in filters.items())]
    return row
def dc(ah,watts,cold=True):
    depth=ah/(.75 if cold else .85)
    R=.01625+(.060 if cold else .035)
    chart=[(0,53),(1,51.6),(5,50.5),(10,48.35),(15,46.4),(18,45.1),(20,44.4),(25,42.3),(27,40.6),(29.281,37)]
    for (a,b),(c,d) in zip(chart,chart[1:]):
        if depth<=c:
            v=b+(d-b)*(depth-a)/(c-a)-(2.2 if cold else .95)
            return .5*(v+sqrt(v*v-4*R*watts))
    return 0
def load(power,u=False):
    floor=(42.5 if u else 48)*.9555-.48-2.4
    card=power*floor/(floor-1.125)
    # Hot efficiency proxy. Overload extrapolation only to indicate failure.
    eta=[.750,.825,.825,.859,.872,.883,.892,.899,.900,.904]
    x=min(10,card/60);i=min(8,int(x)-1)
    aux=(129.94871795+.70)/.81+67.5+13+.90 if u else 102.16/.82+12
    return card,aux+card/(eta[i]+(x-1-i)*(eta[i+1]-eta[i]))
peak=[load(397,True)[1],load(395)[1]]
def integrate(seq,cold):
    q=[0.,0.];elapsed=0;first=None;fail=None;prefix=None
    for sec,*p in seq:
        n=ceil(sec/2)
        if not n:continue
        dt=sec/n
        for _ in range(n):
            v=[dc(u,w,cold) for u,w in zip(q,p)]
            if min(v)<39.2:return q,elapsed/60,first,fail,prefix
            rate=[w/b/3600 for w,b in zip(p,v)]
            if elapsed<=10800<=elapsed+dt:prefix=[u+s*(10800-elapsed) for u,s in zip(q,rate)]
            for j,s in enumerate(rate):
                if first is None and q[j]+s*dt>15.6:first=((elapsed+(15.6-q[j])/s)/60,'UD'[j])
                q[j]+=s*dt
            elapsed+=dt
            if fail is None and min(dc(1.25*u,w,cold) for u,w in zip(q,peak))<40:fail=elapsed/60
    return q,elapsed/60,first,fail,prefix
fmt=lambda values:tuple(round(x,4) for x in values)
for (case,name),seq in zip(labels,samples):
    for cold in (False,True):
        env='cold' if cold else 'service'
        row=one('profiles',case=case,mode='stress',env=env,route=name,n='1')
        for j in (0,1):close(sum(t[0]*t[1+j]/3600 for t in seq),row['UD'[j]+'Wh'])
        q,t,first,fail,prefix=integrate(seq,cold)
        if name=='survey':
            close(first[0],row['reserve_first_leg'].split()[0],.10)
            print(env,'survey minutes reserve, last integration, first 40V burst miss',fmt([first[0],t,fail]) if fail else (first[0],t,None))
            continue
        for j in (0,1):close(q[j],row['UD'[j]+'Ah'])
        print(case,name,env,'Ah',fmt(q),'first reserve min',first and round(first[0],3),'first burst miss min',fail and round(fail,3))
        if name=='mixed4' and case=='wired' and cold:
            row=one('prefix',case=case,mode='stress',route=name,env=env)
            close(prefix[0],row['UA']);close(prefix[1],row['DA'])
            print('cold first 180 min Ah',fmt(prefix))
        if name=='mixed3' and cold:
            volts=[dc(1.25*x,y) for x,y in zip(q,peak)]
            print(case,'cold endpoint U,D burst V',fmt(volts))
            if case=='wired':
                for j in (0,1):close(volts[j],one('path',rail='UD'[j],study=name,other_mohm='10.0')['V'])
# Rebuild the nominal parked reference support reactions. Exact torque pairs versus independent extrema.
row=one('mass',study='reference',case='park_test',unit='5.0')
W=float(row['kg'])*9.80665;R=29.36875
rear=[(-202-x,-y)for x,y in [(R,0),(0,R),(-R,0),(0,-R)]]
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def lever(r):
    a=sqrt(r*r-(31.75/2)**2)-6.35
    return sqrt(r*r-a*a),a
t=lever(70)[0];b,d=lever(38.1)
front=[];rearTorque=[];grip=[]
for dx,dy,(lx,ly),(rx,ry) in product((-24,0,24),(-24,0,24),rear,rear):
    g=(float(row['x'])+dx,float(row['y'])+dy)
    p=[(176,236),(176,-236),(lx,197+ly),(rx,-197+ry)]
    fractions=[]
    for tri in combinations(range(4),3):
        m,n,o=[p[k]for k in tri]
        q=[cross(n,o,g),cross(o,m,g),cross(m,n,g)]
        q=[x/cross(m,n,o) for x in q]
        if min(q)<-1e-8:continue
        a,c=[q[tri.index(k)]if k in tri else 0 for k in (0,1)]
        fractions.append(a+c)
        for l,r in ((a,c),(c,a)):front.append((.0015*W*(t*l+4.9),.0015*W*t*r))
    f=min(fractions);F=1.5*((1-f)*b/d+.07)
    rearTorque.append(.07*W*F);grip.append(F/f)
def motor(pair):
    amps=[x*247/(7360*.0884*.65) for x in pair]
    return (3*.24*sum(a*a for a in amps)+sum(pair)*.06/.07/.65)/.90,max(amps)
q=float(one('path',rail='D',study='mixed3',other_mohm='10.0')['Ah'])
p=max(a for a,_ in front);T=max(rearTorque)
print('rear grip <=.60',sum(x<=.60 for x in grip),'of',len(grip))
for label,pair in [('front',(p,.0015*W*(t+4.9)-p)),('paired front',max(front,key=motor)),('shared',(T/2,T/2)),('one',(T,0))]:
    watts,amps=motor(pair);card,pack=load(watts);v=dc(1.25*q,pack)
    if label!='paired front':close(watts,one('peak',rail='D',case=label,curve='challenge',point='cold_end')['cardW'],.006)
    print(label,'controller W, max Arms, card W, pack W, loaded V, pack A',fmt([watts,amps,card,pack,v,pack/v]))
desk=one('profiles',case='wired',mode='stress',env='cold',route='desk',n='4')
print('desk cold passes',desk['screen'],'of 4, smallest Ah headroom',round(15.6-float(desk['UAh']),4))
