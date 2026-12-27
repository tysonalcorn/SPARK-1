# SPDX-License-Identifier: MIT
"""G72 joined plate snapshots. Solve directly for vertical and horizontal ground reactions.
Linearized camber and pitch, no lateral dynamics. SciPy HiGHS, N and mm.
"""
import csv,sys,math,itertools
import numpy as np
from scipy.optimize import linprog
from pathlib import Path
base=Path(sys.argv[1])
def table(name):
    with (base/(name+'.csv')).open() as f:return list(csv.DictReader(f))
growth=next(r for r in table('loaded') if r['study']=='station' and r['name']=='park' and r['config']=='growth')
mass,x,y,z=map(float,[growth[k] for k in 'kg x y z'.split()])
x+=24
y-=24
weight=9.80665*mass
grip={'uniform':(.6,.6),'dryplus':(.8,.8),'splitR':(.6,.2),'splitL':(.2,.6)}
track=np.array((241.5,-241.5,241.5,-241.5))
span=np.array([176,176,-198,-198])
V=np.eye(12)[:4]
H=np.eye(12)[4:8]
fx=H.sum(axis=0)
deg=math.radians
def cases(row):
    d=int(row['d'])
    theta=deg(int(row['angle']))
    h=float(row['height'])
    if row['profile']=='flat':
        yield np.zeros(4),np.zeros(4)
        return
    gap=(5 if row["profile"]=="seam" else 31.75)/math.cos(theta)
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
# Four wheel reactions, three mean-plane degrees of freedom and required peak moment.
T0,P,Q,M=np.eye(12)[8:]
def solve(a,s,e,mode):
    d=int(a['d']);h=float(a['height']);g=float(a['grade'])
    W=weight/math.hypot(1,g)
    ascent=mode=='travel'and h>=0
    hold=mode.endswith('hold')
    F=g*W+weight*(.07 if ascent else 0 if hold else -.05)
    mu=np.array(grip[a['mu']]*2)
    c=np.sqrt(1-s*s)
    n=V*c[:,None]-H*s[:,None];t=V*s[:,None]+H*c[:,None]
    # P,Q are displacement amplitudes between axle extremes and track extremes.
    # The frame height at corner i is T0 + (x+11)/187 P + y/241.5 Q.
    rig=T0+(span[:,None]+11)/187*P+track[:,None]/241.5*Q
    hub=e+75*(c-1)
    eqs=[fx,V.sum(0),(d*span+75*s)@V-e@H+W*d*(z-75)*P/187,
         track@V+W*(z-75)*Q/241.5,track@H+F*(z-75)*Q/241.5]
    rhs=[F,W,W*d*x-z*F,W*y,F*y]
    if mode.startswith('RF'):eqs.append(t[1]);rhs.append(0)
    iq=list(1.5*t-mu[:,None]*n)+list(-1.5*t-mu[:,None]*n)+list(.1125*t-M)+list(-.1125*t-M)
    if ascent:iq.extend(-t)
    if mode.endswith('stop'):iq.extend(t)
    vbest=np.inf
    downhill=np.array([1,-1,-1,1])
    torsion=hub@downhill
    for j in [-1,0,1,2,3]:
        if j==-1 and abs(torsion)>W/400:continue
        if j!=-1 and torsion*downhill[j]>W/400:continue
        active=[i for i in range(4) if i!=j]
        A=eqs+list((V/400+rig)[active]);b=rhs+list(hub[active])
        U=iq+list(-n[active]);q=[0.]*len(iq)+[-5.]*len(active)
        if j!=-1:
            A.extend((H[j],V[j]));b.extend((0.,0.))
            U.append(-rig[j]);q.append(-hub[j])
        r=linprog(M,U,q,A,b,bounds=(None,None),method='highs')
        if r.status not in (0,2):r=linprog(M,U,q,A,b,bounds=(None,None),method='highs-ipm',options={'presolve':False})
        assert r.status in (0,2),r.message
        if r.success:
            vbest=min(r.fun,vbest)
            if j==-1:break
    return vbest

from collections import Counter
tot=Counter();cache={}
for r in table('joined_trials'):
    k=tuple(r[q]for q in 'profile height angle d grade mu'.split())
    mode=r['mode'];cap=10 if mode.endswith('hold')else 12
    vec=list(cases(r));peak=0.
    for count,(s,e) in enumerate(vec,1):
        v=solve(r,s,e,mode)
        if math.isfinite(v):peak=max(peak,v)
        if v>cap+1e-7:break
    assert abs(peak-float(r['peak']))<2e-5 and count==int(r['count']) and int(v<=cap+1e-7)==int(r['success']),(r,v,peak,count)
    cache.setdefault(k,{})[mode]=v<=cap+1e-7
assert len(cache)==272
for k,a in cache.items():
    assert len(a)==5
    f=k[0]+' '+('rise' if float(k[1])>0 else 'nonrise')
    tot[f,'paths']+=1
    for name,on in a.items():tot[f,name]+=on
    tot[f,'ok']+=a['travel'] and a['stop'] and a['hold']
    tot[f,'full']+=all(a.values())
print('Profile direction, paths travel stop hold intact RF_stop RF_hold all')
for f in sorted(set(t[0]for t in tot)):
    print(f,*[tot[f,k]for k in 'paths travel stop hold ok RF_stop RF_hold full'.split()])
print('1360 decisions, event counts and peak torques to first miss verified. Static model only.')

