# SPDX-License-Identifier: MIT
"""Independent G73 R70 contact check. Extends the project's R73 force-balance replay. Solve directly for vertical and horizontal ground reactions.
Linearized camber and pitch, no lateral dynamics. SciPy HiGHS, N and mm.
"""
import csv,sys,math,itertools
import numpy as np
from scipy.optimize import linprog
from pathlib import Path
base=Path(sys.argv[1])
def table(name):
    with (base/(name+'.csv')).open() as f:return list(csv.DictReader(f))
mass,x,y,z=137.44708156,7.71845298,-31.12502877,334.69102942 # G72/station/park/growth, R73 published loaded.csv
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
    # Intersect radius-70 circles around the tips, clipping to flat surfaces.
    length=math.hypot(gap,h)
    u=math.asin(h/length)
    cut=70*math.cos(u+math.acos(length/140))
    if cut<0:cut=gap-math.sqrt(140*h-h*h)
    if cut>gap:cut=math.sqrt(-140*h-h*h)
    advance=span*d+track*math.tan(theta)
    for origin,eps in itertools.product(sorted(set(advance),reverse=True),(-1.e-5,1.e-5)):
        rel=advance-origin+eps
        contact=np.where(rel<0,0,gap)
        horiz=contact-(cut+rel)
        sine=np.where(rel<0,np.minimum(0,horiz),np.maximum(0,horiz))/70
        yield sine,contact*(h/gap)
# Four wheel reactions, three mean-plane degrees of freedom and required peak moment.
T0,P,Q,M=np.eye(12)[8:]
def solve(a,s,e,mode,lost,weight):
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
    hub=e+70*(c-1)
    eqs=[fx,V.sum(0),(d*span+70*s)@V-e@H+W*d*(z-70)*P/187,
         track@V+W*(z-70)*Q/241.5,track@H+F*(z-70)*Q/241.5]
    rhs=[F,W,W*d*x-z*F,W*y,F*y]
    if lost>=0:eqs.append(t[lost]);rhs.append(0)
    iq=list(1.5*t-mu[:,None]*n)+list(-1.5*t-mu[:,None]*n)+list(.105*t-M)+list(-.105*t-M)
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


from collections import defaultdict, Counter
def path(a,kg):
    vec=list(cases(a))
    peak=0.
    for ok,(s,e) in enumerate(vec):
        r=solve(a,s,e,a['mode'],int(a['loss']),kg*9.80665)
        if not math.isfinite(r):return ok,math.inf
        peak=max(peak,r)
    return len(vec),peak
tab=defaultdict(dict)
for a in table('gates'):
    a['angle']=a['skew']
    successes,tq=path(a,mass)
    assert int(a['solved'])==successes+int(not math.isfinite(tq))
    assert int(a['within_grip'])==int(math.isfinite(tq))
    if math.isfinite(tq):assert abs(tq-float(a['peak_if_feasible']))<1.e-5,(a,tq)
    key=tuple(a[k] for k in 'profile height skew d grade mu'.split())
    tab[key][a['mode'],int(a['loss'])]=tq
assert len(tab)==240 and all(len(row)==11 for row in tab.values())
results=Counter()
for key,o in tab.items():
    group=key[0] if key[0]!='rigid' else 'up' if float(key[1])>0 else 'down'
    run=o['travel',-1]
    initial=max(o['hold',-1],o['stop',-1])
    single=max(t for (mode,lost),t in o.items() if lost>=0)
    flags=[True,math.isfinite(run),run<=6.24,run<=25,run<=6.24 and initial<=12,
           run<=25 and initial<=12,run<=6.24 and max(initial,single)<=12,math.isfinite(max(o.values()))]
    for i,flag in enumerate(flags):results[group,i]+=int(flag)
print('2640 graded decisions. Paths, uncapped drive, rated drive, max drive, rated intact, max intact, rated with each fault, any torque with each fault.')
for g in ['flat','seam','up','down']:print(g,*[results[g,i] for i in range(8)])
for r in table('paths'):
    key=tuple(r[k] for k in 'profile height skew d grade mu'.split())
    o=tab[key]
    for name in ['if_EBB','if_max_EBB','any_torque']:
        cap={'if_EBB':6.24,'if_max_EBB':25,'any_torque':1e8}[name]
        req=max(v for (mode,lost),v in o.items() if mode!='travel')
        assert int(r[name])==int(o['travel',-1]<=cap and req<=(12 if cap<100 else cap))
counts=Counter()
for a in table('level'):
    a.update(angle=a['skew'],height=a['offset'],mode=a['task'],grade=0)
    solved,tq=path(a,mass)
    assert solved==int(a['ok']) and math.isfinite(tq)==(not a['failed_at'])
    if math.isfinite(tq):assert abs(tq-float(a['peak_Nm']))<1.e-5
    assert (tq<=(6.24 if a['task']=='travel' else 12))==bool(int(a['under']))
    if a['profile']=='rigid':
        k=(a['task'],int(a['loss']))
        counts[k,'n']+=1
        counts[k,'grip']+=int(math.isfinite(tq))
        counts[k,'under']+=int(tq<=(6.24 if a['task']=='travel' else 12))
print('840 ungraded decisions. Sharp sill by task, lost output (-1 none, 1 RF), paths, feasible before torque limit, within limit.')
for k in sorted(set(k for k,col in counts)):print(*k,*[counts[k,c]for c in ['n','grip','under']])
end=Counter()
for a in table('overlay'):
    h=abs(float(a['h']))
    a.update(angle=0,height=a['h'],mode=a['task'],profile='flat' if h==0 else 'seam' if h==1 else 'rigid')
    ok,tq=path(a,float(a['mass_kg']))
    assert math.isfinite(tq)==bool(int(a['grip']))
    if math.isfinite(tq):assert abs(tq-float(a['Nm']))<1.e-5
    valid=tq<=(6.24 if a['task']=='travel' else 12)
    assert valid==bool(int(a['under']))
    if h>1:
        end[a['unit'],'n']+=1
        end[a['unit'],'ok']+=int(valid)
for name in ['audit','growth']:print('Overlay at fixed CG',name,end[name,'ok'],'of',end[name,'n'],'sharp task rows within limit.')
print('No travel required after a fault. Signed tire effort in net mode is not passive braking. No release.')

