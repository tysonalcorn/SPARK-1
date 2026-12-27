# SPDX-License-Identifier: MIT
"""Independent S58 planar traction proof using convex polygon intersections. No solver."""
from pathlib import Path
from math import sqrt,hypot
from collections import Counter
import csv,sys
data=Path(sys.argv[1])
def read(f):
    with (data/(f+'.csv')).open(encoding='utf-8-sig') as src:
        return list(csv.DictReader(src))
cg={r['case']:tuple(float(r[k]) for k in ('kg','x','y','z')) for r in read('mass58')}
def clip(P,g):
    # Keep points for which affine residual g is nonnegative.
    Q=[]
    for A,B in zip(P,P[1:]+P[:1]):
        a,b=g(*A),g(*B)
        if a>=-1e-8: Q.append(A)
        if (a>=-1e-8)!=(b>=-1e-8):
            Q.append(tuple(x+(y-x)*a/(a-b) for x,y in zip(A,B)))
    return Q
def check(r,second,torque,passive=False):
    m,x,y,z=cg[dict(park='D2',reach='D2_reach',growth='sizing_only').get(r['scope'],r['scope'])]
    dr,h,j,me,mf,f,dx,dy=[float(r[k]) for k in 'direction rise grade mu_lip mu_floor RF_open dx dy'.split()]
    x+=dx
    y+=dy
    r0=75
    gap=31.75
    b=abs(h)
    chord=hypot(gap,h)
    sag=0 if 2*r0*b-b*b>=gap*gap else r0-b/2-gap*sqrt((r0/chord)**2-.25)
    c=1-(b+sag)/r0
    s=sqrt(1-c*c)*(1 if h>0 else -1)
    front=(dr>0)!=second
    a=dr*(176 if front else -198)+r0*s
    d=dr*(-198 if front else 176)
    W=m*9.80665/hypot(1,j)
    demand=j+.07 if h>0 else -j-.05*hypot(1,j)
    pitch=W*(dr*x-(z-r0)*h*second/374-z*demand)
    low=high=0
    for right in (True,False):
        V=W*(.5+(-1 if right else 1)*y/r.get('track',458))
        H=V*demand
        # v,q are edge reaction in world vertical, horizontal coordinates.
        N=lambda v,q:c*v-s*q
        T=lambda v,q:s*v+c*q
        F=lambda v,q:H-q
        C=[lambda v,q:N(v,q)-5,lambda v,q:V-v-5]
        for i in (-1,1):
            C.extend([lambda v,q,i=i:me*N(v,q)+1.5*i*T(v,q),
                      lambda v,q,i=i:mf*(V-v)+1.5*i*F(v,q),
                      lambda v,q,i=i:torque+1.5*.075*i*T(v,q),
                      lambda v,q,i=i:torque+1.5*.075*i*F(v,q)])
        if h>0:C.extend([T,F])
        elif passive:C.extend([lambda v,q:-T(v,q),lambda v,q:-F(v,q)])
        if right and f:
            zero=T if front else F
            C.extend([zero,lambda v,q:-zero(v,q)])
        B=3*W
        P=[(-B,-B),(B,-B),(B,B),(-B,B)]
        for g in C:
            P=clip(P,g)
            if not P:return False
        moment=[a*v-max(h,0)*q+d*(V-v)-h*second*(H-q) for v,q in P]
        low+=min(moment)
        high+=max(moment)
    return low-1e-6<=pitch<=high+1e-6
cases=read('allocation')
t=Counter()
for r in cases:
    route='climb' if float(r['rise'])>0 else 'descend'
    tag=(r['scope'],route,r['RF_open'])
    ok=lambda tau,p=False:all(check(r,b,tau,p) for b in (False,True))
    assert ok(1e5)==bool(int(r['force'])) and ok(25)==bool(int(r['rated25'])),r
    for name,score in [('n',1),('relaxed',int(r['force'])),('25',int(r['rated25'])),('25passive',ok(25,True)),('8passive',ok(8,True))]:
        t[tag,name]+=score
print('Rows agree on force feasibility and 25 Nm intersection for both phases:',len(cases))
print('scope direction RF_open | N relaxed 25Nm 25noassist 8noassist')
for tag in sorted({k[0] for k in t}):
    print(*tag,'|',*(t[tag,k] for k in ('n','relaxed','25','25passive','8passive')))
print('No-assist bars positive tangent force in descent. 8 Nm per wheel is a sensitivity only.')

data=Path(sys.argv[2])
cg.update({r['scenario']:tuple(float(r[k]) for k in ('kg','x','y','z')) for r in read('custom_centers') if r['pose']=='park'})
u=Counter()
for e in read('edge'):
    r=dict(scope=e['scenario'],direction=e['dr'],rise=e['h'],grade=e['grade'],mu_lip=e['lip'],mu_floor=e['floor'],RF_open=int(e['dead']=='RF'),dx=e['dx'],dy=e['dy'],track=462)
    ok=lambda tau:all(check(r,b,tau) for b in (False,True))
    for col,tau in [('both',1e5),('at20',20),('at24',24)]:
        assert ok(tau)==bool(int(e[col])),r
        u[e['dead'],col]+=int(e[col])
    u[e['dead'],'N']+=1
print('G60 RF state, N, relaxed, 20, 24 Nm. Both phases agree for all 640 cases.')
for k in ('none','RF'):
    print(k,*(u[k,m]for m in ('N','both','at20','at24')))

