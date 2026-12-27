# SPDX-License-Identifier: MIT
"""G71 snapshots. Solve directly for vertical and horizontal ground reactions.
Linearized camber and pitch, no lateral dynamics. SciPy HiGHS, N and mm.
"""
import csv,sys,math,itertools
import numpy as np
from scipy.optimize import linprog
from pathlib import Path
base=Path(sys.argv[1])
def table(name):
    with (base/(name+'.csv')).open() as f:return list(csv.DictReader(f))
growth=next(r for r in table('gross') if r['pose']=='park' and float(r['each'])==.45)
mass,x,y,z=map(float,[growth[k] for k in 'kg x y z'.split()])
x+=24
y-=24
weight=9.80665*mass
grip={'uniform':(.6,.6),'dryplus':(.8,.8),'splitR':(.6,.2),'splitL':(.2,.6)}
track=np.array((232,-232,232,-232))
span=np.array([176,176,-198,-198])
V=np.eye(8)[:4]
H=np.eye(8)[4:]
fx=H.sum(axis=0)
deg=math.radians
def cases(row):
    d=int(row['d'])
    theta=deg(int(row['angle']))
    h=float(row['height'])
    if row['profile']=='flat':
        yield np.zeros(4),np.zeros(4)
        return
    gap=31.75/math.cos(theta)
    # Intersect radius-75 circles around the tips, clipping to flat surfaces.
    length=math.hypot(gap,h)
    u=math.asin(h/length)
    cut=75*math.cos(u+math.acos(length/150))
    if cut<0:cut=gap-math.sqrt(150*h-h*h)
    if cut>gap:cut=math.sqrt(-150*h-h*h)
    advance=span*d+track*math.tan(theta)
    for origin,eps in itertools.product(sorted(set(advance),reverse=True),(-1.e-5,1.e-5)):
        rel=advance-origin+eps
        contact=np.where(rel<0,0,gap)
        horiz=contact-(cut+rel)
        sine=np.where(rel<0,np.minimum(0,horiz),np.maximum(0,horiz))/75
        yield sine,contact*(h/gap)
def check(row,phase,j,relax=False):
    d=int(row['d'])
    tilt=float(row['grade'])
    rise=float(row['height'])
    mu=np.tile(grip[row['mu']],2)
    weight_n=weight/math.hypot(1,tilt)
    r=d*(z-75)/748*np.array([1,1,-1,-1])
    t=(z-75)/464*np.array([1,-1,0,0])
    eq=np.array([-1,1,1,-1])/464
    target=weight_n*tilt
    if phase=='travel':target+=.07*weight_n if rise>=0 else -.05*weight
    for s,e in cases(row):
        c=np.sqrt(1-s*s)
        start=e-75*(1-c)
        pitch=d*x-r@start
        lateral=y-t@start
        n=V*c[:,None]-H*s[:,None]
        tang=H*c[:,None]+V*s[:,None]
        eqs=[V.sum(0),(d*span+75*s-weight_n*r/400)@V+(z-e)@H,
             (track-weight_n*t/400)@V,(track-lateral)@H,V[2]-V[3]]
        rhs=[weight_n,weight_n*pitch,weight_n*lateral,0,0]
        le=list(-n)+list(1.5*tang-mu[:,None]*n)+list(-1.5*tang-mu[:,None]*n)
        maxs=[-5]*4+[0]*8
        if not relax:
            for sign in (1,-1):
                le.extend(sign*tang)
                maxs.extend([(22 if phase=='hold' else 20)/.1125]*4)
                le.append(-sign*eq@V/400)
                maxs.append(deg(2)-sign*eq@start)
        if phase in ('drag','net'):
            le.extend([fx,-fx])
            maxs.extend([target-.02*weight,-target+.15*weight])
        else:eqs.append(fx);rhs.append(target)
        if phase=='drag' or (phase=='travel' and rise>=0):
            le.extend(tang if phase=='drag' else -tang)
            maxs.extend([0]*4)
        if j>=0:eqs.append(tang[j]);rhs.append(0)
        sol=linprog(np.zeros(8),le,maxs,eqs,rhs,bounds=(None,None),method='highs')
        assert sol.status in (0,2),sol.message
        if sol.status==2:return 0
    return 1
rows=table('routes')
assert len(rows)==240
counts={}
for q in rows:
    profile=q['profile']
    idx=(profile,float(q['height'])>0)
    travel,stationary,stop=[check(q,p,-1) for p in ['travel','hold','drag']]
    holds=[check(q,'hold',i) for i in range(4)]
    stops=[check(q,'drag',i) for i in range(4)]
    net=check(q,'net',1)
    normal=travel*stationary*stop
    result=[travel,stationary,stop,normal,stops[1],net,min(holds),min(stops),normal*min(stops)*min(holds)*net]
    assert result==[int(q[k])for k in 'travel static drag intact RF_open_stop RF_net one_hold one_stop all_modes'.split()],(q,result)
    # Stronger drive torque alone cannot repair infeasible equilibrium.
    unlimited=check(q,'drag',1,True) if not stops[1] else 1
    counts.setdefault(idx,np.zeros(7,int))
    counts[idx]+=[1,travel,normal,stops[1],unlimited,min(holds),result[-1]]
print('profile, positive rise, cases, travel, intact, RF drag, RF drag unlimited torque and articulation, any-one hold, full')
for key,v in sorted(counts.items()):print(*key,*v)
print('All 240 rows, nine decisions each. Quasistatic snapshots only.')

