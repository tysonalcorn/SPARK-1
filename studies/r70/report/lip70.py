# SPDX-License-Identifier: MIT
"""Independent equilibrium feasibility by half-plane elimination, without a solver.
Usage: python3 lip70.py path/to/G69/results. Inputs combined.csv, loadout.csv.
R70 research only. Each contact is a slice, not a wheel or brake qualification.
"""
import csv,sys,math,itertools
from pathlib import Path
from functools import lru_cache
def rows(file):
    with (Path(sys.argv[1])/(file+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
# Frozen earlier growth and dispatch comparators. No actual mass or CG measurement.
mass=144.74759539
x,y,z=7.36861151+24,-30.54707477-24,329.86193882
r=75
g=9.80665
f=.1125  # Nm per tangential N incl 1.5 screening factor
def shape(d,a,kind,h):
    ang=math.radians(a)
    w=31.75 if abs(h)>1 else 10
    gap=w/math.cos(ang)-(40*abs(math.tan(ang)) if kind=='wide' else 0)
    length=math.hypot(gap,h)
    # Center elevation at simultaneous two-lip contact or at the higher edge.
    dh=max(abs(h),abs(h)*.5+r-gap*math.sqrt((r/length)**2-.25)) if gap**2>2*r*abs(h)-h*h else abs(h)
    C=1-dh/r
    S=math.copysign(math.sqrt(1-C*C),h)
    X=(176*d,176*d,-198*d,-198*d)
    Y=(226.7,-226.7)*2
    phase=[xx+yy*math.tan(ang) for xx,yy in zip(X,Y)]
    for level in sorted(set(phase),reverse=True):
        p=[(xx+S*r,max(0,h),C,S) if q==level else (xx,h if q>level else 0,1,0) for q,xx in zip(phase,X)]
        l=[zz+r*(c-1) for _,zz,c,_ in p]
        cx=d*x-(z-r)*(l[0]+l[1]-l[2]-l[3])*d/748
        cy=y-(z-r)*(l[0]+l[2]-l[1]-l[3])/906.8
        yield p,cx,cy
def cut(poly,a,b,c):
    # Intersect polygon of (left pitch/400, total horizontal force) with aP+bQ+c >= 0.
    if not poly:return []
    x0,y0=poly[-1]
    v=a*x0+b*y0+c
    out=[]
    for i,j in poly:
        u=a*i+b*j+c
        if (v>=-1e-8)!=(u>=-1e-8):
            t=max(0,min(1,v/(v-u)))
            out.append((x0+t*(i-x0),y0+t*(j-y0)))
        if u>=-1e-8:out.append((i,j))
        v,x0,y0=u,i,j
    return out
def check(site,d,mode,lost,braced,mu,grade,m,cap):
    p,cx,cy=site
    W=m*g/math.hypot(1,grade)
    qmin,qmax=grade*W-.15*m*g,grade*W-.02*m*g
    if mode=='hold':qmin=qmax=grade*W
    if mode=='up':qmin=qmax=(grade+.07)*W
    if mode=='down':qmin=qmax=grade*W-.05*m*g
    poly=[(-1e4,qmin),(1e4,qmin),(1e4,qmax),(-1e4,qmax)]
    for side in (0,1):
        k=.5+(1-2*side)*cy/453.4
        weight=W*k
        # Unknown H at front. Side moment fixes front V, yaw fixes total H.
        A,B=p[side],p[side+2]
        D=A[0]-B[0]
        # Coefficients of H, P, Q, constant
        v=((A[1]-B[1])/D,(1-2*side)*400/D,(B[1]*k-side*z)/D,(side*W*cx-B[0]*weight)/D)
        lo=[];hi=[];flat=[]
        for index,V,H in [(side,v,(1,0,0,0)),(side+2,(-v[0],-v[1],-v[2],weight-v[3]),(-1,0,k,0))]:
            _,_,c,s=p[index]
            def lin(a,b,u=0):
                i,j,l,o=(a*vv+b*hh for vv,hh in zip(V,H))
                o+=u
                if abs(i)<1e-12:flat.append((j,l,o))
                elif i>0:lo.append((-j/i,-l/i,-o/i))
                else:hi.append((-j/i,-l/i,-o/i))
            lin(c,-s,-5)
            for sig in (-1,1):
                lin(mu[side]*c+sig*1.5*s,-mu[side]*s+sig*1.5*c)
                if index==lost or cap is not None:lin(sig*s,sig*c,0 if index==lost else cap/f)
            if mode=='up':lin(s,c)
            if mode=='drag':lin(-s,-c)
            if braced:
                share=.5+((cx+11*d)/374)*d*(1 if index<2 else -1)
                lin(1,0,.05*W-weight*share)
                lin(-1,0,.05*W+weight*share)
        for a,b,c in flat:
            poly=cut(poly,a,b,c)
            if not poly:return False
        for a,b,c in lo:
            for aa,bb,cc in hi:
                poly=cut(poly,aa-a,bb-b,cc-c)
                if not poly:return False
    return True
@lru_cache(None)
def count(h,a,kind,grip,m):
    mu={'dry':(.6,.6),'good':(.8,.8),'splitL':(.2,.6),'splitR':(.6,.2)}[grip]
    score=[0]*4
    for d,offset,slope in itertools.product((-1,1),(h,-h),(-.02,0,.02)):
        positions=list(shape(d,a,kind,offset))
        def good(mode,lost,limit):
            return all(check(s,d,mode,lost,kind=='share',mu,slope,m,limit) for s in positions)
        for limited in (0,1):
            if not good('up' if offset>0 else 'down',-1,23 if limited else None):continue
            if not all(good('hold',k,12 if limited else None) for k in range(-1,4)):continue
            for j,policy in enumerate(('drag','balance')):
                if all(good(policy,k,20 if limited else None) for k in range(-1,4)):score[2*j+limited]+=1
    return tuple(score)
def test():
    src=rows('combined')
    assert len(src)==120
    for row in src:
        actual=count(float(row['h']),float(row['angle']),row['variant'],row['grip'],mass)
        i=2*(row['policy']=='balance')
        assert actual[i:i+2]==(int(row['free']),int(row['capped'])),(row,actual)
    print('120/120 joint comparisons reproduced independently. Entries are drag free/capped then balance free/capped.')
    for m in (mass,*[float(x['total_kg']) for x in rows('loadout') if x['option']!='stock_only']):
        for h in (1,6.35,12.7):
            cases=[count(h,0,'narrow',grip,m) for grip in ('good','dry','splitR','splitL')]
            print('%.3f kg | %.2f mm, square | good dry splitR splitL'%(m,h),*cases)
if __name__=='__main__':test()
