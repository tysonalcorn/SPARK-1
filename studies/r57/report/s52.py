"""S52-Q independent bounds. Standard library only. N, mm, kg."""
from math import sqrt,hypot,ceil,floor
from itertools import product
from pathlib import Path
from csv import DictReader
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../S52/studies/s52')
def read(name):
    with (base/'out'/name).open() as f: return list(DictReader(f))
P=[(r['pose'],*[float(r[k]) for k in ('kg','x','y','z')]) for r in read('Q_mass.csv')
   if r['pose'] in ('park_test','reach500','margin') and
   (float(r['per_drive']),float(r['extra'])) in ((4,0),(5,0),(6,2))]
assert len(P)==9
print('S52-Q support correction, EE54 and two added bays. Park 5 kg per drive, kg and CG mm',*[round(v,5) for v in P[3][1:]])
cases=list(product(P,(-24,0,24),(-24,0,24),(-.05,0,.05)))
R=70
H=6.35
gap=31.75
# Two sharp corners simultaneously touching the same disk.
u=gap/2-H*sqrt((R/hypot(gap,H))**2-.25)
assert u>0 and abs(sqrt(R*R-u*u)-sqrt(R*R-(gap-u)**2)-H)<1e-10
# Solve continuous admissible front longitudinal force intervals at target grip and current.
def bounds(case,d,tail,side,mu=.60):
    (_,m,x,y,z),dx,dy,twist=case
    load=m*9.80665
    W=load*(1+side*(y+dy)/236)/2
    drag=.07*W
    C=1-d/R
    S=sqrt(1-C*C)
    xr=-202+R*S*tail
    span=176+R*S*(1-tail)-xr
    X=x+dx-(z-R)*H/378*tail
    def slack(t):
        p=((X-xr)*W+(tail*H-z)*drag+H*(1-tail)*t)/span+load*twist*side
        vals=[]
        for a,v,h in [(1-tail,p,t),(tail,W-p,drag-t)]:
            normal,tangent=(C*v-S*h,S*v+C*h) if a else (v,h)
            vals.extend([normal-5,tangent,mu*normal-1.5*tangent,
                         7.6*.167*(7360/247)*.65/.070-1.5*tangent])
        return vals
    lo,hi=-.8*W,.8*W
    for a,b in zip(slack(0),slack(W)):
        if b>a: lo=max(lo,-a*W/(b-a))
        elif b<a: hi=min(hi,-a*W/(b-a))
        elif a<0: return False,False
    return lo<=hi,lo<=hi and floor(hi/(.002*W))>=ceil(lo/(.002*W))
for d in [H+R-sqrt(R**2-(gap/2)**2),H+R-sqrt(R**2-u**2)]:
    for tail in [0,1]:
        Q=[(case,side) for case in cases if case[0][0]!='reach500' for side in (-1,1)]
        c=[bounds(case,d,tail,s) for case,s in Q]
        ok=[sum(a[i] and b[i] for a,b in zip(c[::2],c[1::2])) for i in [0,1]]
        lo,hi=0,1
        for _ in range(18):
            h=(lo+hi)/2
            if all(bounds(case,d,tail,s,h)[0] for case,s in Q): hi=h
            else:lo=h
        print('depth, tail, continuous/grid pairs of 162, grip for all',round(d,5),tail,ok,round(hi,5))
# Fixed deceleration target, loss of FR or FL brake. Each surviving rear must take all that side.
for a in (.04,.05,.07,.10):
    A=[[],[]];yaw=[]
    for (_,m,x,y,z),dx,dy,t in cases:
        w=m*9.80665
        yaw.append(abs(y+dy)*a*w/1000)
        for col,sign in zip(A,(-1,1)):
            share=(1+sign*(y+dy)/236)/2
            # Rear fraction of side load = f0 - z*a/378 with a in g.
            f0=(176-x-dx)/378-sign*t/share
            amax=.6*f0/(1.5+.6*z/378)
            col.append((amax,1.5*a*.070*w*share,.60*.070*w*share*(f0-z*a/378)))
    print('g, FR/FL/fore passes of 243, peak equal sides yaw at target Nm',a,
          *[sum(r[0]>=a for r in c) for c in A],sum(min(r[0],l[0])>=a for r,l in zip(*A)),round(max(yaw),5))
    print('common torque lower and upper Nm for a single diagonal left',
          round(max(r[1] for c in A for r in c),5),round(min(r[2] for c in A for r in c),5))
    if a==.10:
        print('front brake lost limiting g, arm and far',*[round(min(r[0] for r in c),5) for c in A])
# Straight compound transition using the two half-plane height functions, plus extra 1 mm axle compression.
def rise(x,r):
    h1=sqrt(max(0,r*r-max(0,x)**2))
    h2=H+sqrt(max(0,r*r-max(0,gap-x)**2))
    return max(h1,h2)-r
for row in read('sweep.csv'):
    if float(row['h'])!=H or float(row['gap'])!=gap or row['catch']=='old':continue
    s,x,r,c=map(float,[row[k] for k in ('direction','x','radius','ground')])
    def free(p):
        f,b=rise(s*(p+176),R),rise(s*(p-202),R)
        pitch=(f-b)/378
        return b+(x+202)*pitch+c-rise(s*(p+x-pitch*(r+c-R)),r)
    m0=min(free(i/20) for i in range(-8000,8001))
    assert abs(m0-float(row['min_clear']))<1e-6
    print(row['catch'],'direction, nominal gap and after 1 mm uniform settlement',int(s),round(m0,4),round(m0-1,4))
# Small-angle gravity after losing both arm-side primary contacts. Brakes impose no force here.
from itertools import combinations
def area(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def settle(x,y,z,points):
    for tri in combinations(points,3):
        (a,b,c)=tri
        d=area(a,b,c)
        if not d:continue
        sx=((b[2]-a[2])*(c[1]-a[1])-(b[1]-a[1])*(c[2]-a[2]))/d
        sy=((c[2]-a[2])*(b[0]-a[0])-(c[0]-a[0])*(b[2]-a[2]))/d
        drop=lambda X,Y:a[2]+sx*(X-a[0])+sy*(Y-a[1])
        if any(drop(i,j)>k+1e-6 for i,j,k in points):continue
        p=(x+z*sx,y+z*sy)
        shares=[area(i,j,p)/d for i,j in [(b,c),(c,a),(a,b)]]
        if min(shares)>=0:
            return drop(x,y)+z*(sx*sx+sy*sy)/2,dict(zip(tri,shares))
bridge=(58,-198,5)
L=[(176,236,0),(-202,236,0),(58,198,5),bridge,(182,-5,1.5),(-206,-5,3.5)]
for pts in (L,L[:4],L[:3]+L[4:]):
    lifts=[]
    for (_,m,x,y,z),dx,dy in product(P,(-24,0,24),(-24,0,24)):
        fit=settle(x+dx,y+dy,z,pts)
        if fit:
            mm,shares=fit
            lifts.append((mm*m*9.80665/1000,shares.get(bridge,0)*m*9.80665))
    print('arm side gone, intact catches/without centers/without arm bridge (in order), balanced /81',len(lifts))
    if pts==L:
        print('peak drop J, bridge N, linear 2 mm peak N (same event)',*[round(k,3) for k in
              (max(e for e,f in lifts),max(f for e,f in lifts),max(1000*e+2*f for e,f in lifts))])

