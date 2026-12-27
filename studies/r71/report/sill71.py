# SPDX-License-Identifier: MIT
"""G70 sharp-lip independent equilibrium test. NumPy and SciPy. Research only."""
from pathlib import Path
import csv, math, sys
from functools import lru_cache
import numpy as np
from scipy.optimize import linprog

folder=Path(sys.argv[1])
def data(name):
    with (folder/(name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

stock,=[r for r in data('mass') if r['mode']=='growth' and r['pose']=='park' and float(r['provision_each'])==.45]
m,cx,cy,z=(float(stock[t]) for t in ('kg','x','y','z'))
R=75.
W=m*9.80665
X=(176,176,-198,-198)
Y=(232,-232,232,-232)
surfaces={'uniform':(.6,.6),'dryplus':(.8,.8),'splitL':(.2,.6),'splitR':(.6,.2)}
@lru_cache(None)
def sites(d,h,angle):
    alpha=math.radians(angle)
    g=31.75/math.cos(alpha)
    leads=[d*x+math.tan(alpha)*y for x,y in zip(X,Y)]
    # Locate the transition by bisection on the wheel support heights.
    def touch(u):
        near=max(u,0)
        far=max(g-u,0)
        return (math.sqrt(max(0,R*R-near*near)),h+math.sqrt(max(0,R*R-far*far)))
    a,b=-R,R
    for _ in range(60):
        j=(a+b)/2
        e,f=touch(j)
        if e>f:a=j
        else:b=j
    loc=[]
    for lead in sorted(set(leads)):
        for dx in (-1e-5,1e-5):
            pts=[]
            for i,x in enumerate(leads):
                u=b+dx+(x-lead)
                e,f=touch(u)
                arm,ht=(-max(u,0),0) if e>=f else (max(g-u,0),h)
                pts.append((d*X[i]+arm,ht,arm/R,math.sqrt(1-(arm/R)**2),max(e,f)-R))
            loc.append(tuple(pts))
    return loc
# Unknowns are horizontal and vertical reactions at both front positions and net
# horizontal force Q. Side totals follow from force, roll and yaw equilibrium.
@lru_cache(None)
def feasible(site,d,h,grade,surface,k,mode,loss):
    mu=surfaces[surface]
    weight=W/math.hypot(1,grade)
    M,N,O,P=(pt[4] for pt in site)
    x=d*(cx+24-(z-R)*(M+N-O-P)/748)
    y=cy-24-(z-R)*(M+O-N-P)/928
    left=.5+y/464
    HF,HR,VF,VR,Q,C=np.eye(6)
    H=[HF,HR,left*Q-HF,(1-left)*Q-HR]
    V=[VF,VR,left*weight*C-VF,(1-left)*weight*C-VR]
    pitch=z*Q-weight*x*C
    below=[]
    for i,(lever,level,s,c,_) in enumerate(site):
        pitch=pitch+lever*V[i]-level*H[i]
        normal=c*V[i]-s*H[i]
        shear=c*H[i]+s*V[i]
        ceiling=(0 if i==loss else (22 if mode=='hold' else 20))/.1125
        below.append(5*C-normal)
        for sign in (-1,1):
            below.extend([sign*shear-ceiling*C,1.5*sign*shear-mu[i%2]*normal])
        if mode=='drag':below.append(shear)
        if mode=='travel' and h>0:below.append(-shear)
    eq=[pitch/374]
    if k: eq.append(V[0]+V[3]-V[1]-V[2]-k*(M+P-N-O)*C)
    if mode=='drag':bounds=(grade*weight-.15*W,grade*weight-.02*W)
    else:
        demand=grade*weight+((.07*weight if h>0 else -.05*W) if mode=='travel' else 0.)
        bounds=(demand,demand)
    A=np.array(below)
    B=np.array(eq)
    fit=linprog(np.zeros(5),A[:,:5],-A[:,5],B[:,:5],-B[:,5],
                bounds=[(None,None)]*4+[bounds],method='highs')
    assert fit.status in (0,2)
    if fit.success:
        t=np.r_[fit.x,1.]
        assert max(A@t)<1e-5 and max(abs(B@t))<1e-5
    return fit.success
for stiff in (False,True):
    results=[]
    src=data('compliance') if stiff else [r for r in data('cases') if r['profile']=='rigid']
    assert len(src)==192
    for row in src:
        d=int(row['d'])
        h=float(row['offset' if stiff else 'height'])
        a=float(row['a' if stiff else 'angle'])
        g=float(row['grade'])
        k=float(row['k']) if stiff else 0
        def check(mode,loss=-1):
            return all(feasible(s,d,h,g,row['mu'],k,mode,loss) for s in sites(d,h,a))
        travel=check('travel')
        ok=travel and check('hold') and check('drag')
        assert travel==bool(int(row['travel'])) and ok==bool(int(row['intact'])),row
        fault=ok and all(check(op,lost) for lost in ([1] if k else range(4)) for op in ('drag','hold'))
        assert fault==bool(int(row['with_RF_free' if stiff else 'any_one'])),row
        results.append((travel,ok,fault))
        if fault:print('Pass under assumptions only',h,a,d,g,row['mu'])
    print('Finite RF' if stiff else 'Ideal any corner',len(src),'routes. Intact travel, intact with stop and hold, fault counts',*[sum(v) for v in zip(*results)])
print('No status given to intermediate states or collision, lateral and impact behavior.')
