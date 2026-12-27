"""Independent rigid landing cross-check. Optimize over flat axle horizontal force.
No timing, wheel load balancing, recovery or actual safe grip follows.
"""
import csv,math,sys
from pathlib import Path
N=111.89317012256909*9.80665
def point(layout,model,D,grade,step,d,dx,lower):
    # Side view, uphill positive. Relative to the other axle contact on flat ground.
    R=D/2
    gap=31.75
    h=abs(step)
    sign=d if step>0 else -d
    a,b=sorted(x*sign for x in ([176,-198] if layout=='S55'else [166,-166]))
    if not lower:a,b=b,a
    # Find the first simultaneous low and high corner contact by equating both center heights.
    sag=lambda z:R-math.sqrt(R*R-z*z)
    if model=='stack':fall=sag(gap/2)
    else:
        lo,hi=0,gap/2
        for _ in range(48):
            m=(lo+hi)/2
            if sag(gap-m)-sag(m)>h:lo=m
            else:hi=m
        fall=sag(hi)
    Q=h if lower else 0
    theta=math.asin((-fall-Q)/(a-b))
    cx,cz=complex(sign*(9.636025799627063+dx)-b,337.12768014702635-R),complex(math.cos(theta),math.sin(theta))
    X=(a-b)*cz.real+math.sqrt(R*R-(R-h-fall)**2)
    P=cx*cz+complex(0,R)
    co=(R-h-fall)/R
    si=math.sqrt(1-co*co)
    f=grade+(.07 if step>0 else .05*math.hypot(1,grade))
    def forces(flat):
        u=f-flat
        v=(P.real-f*P.imag+(h-Q)*u)/X
        return 1-v,flat,co*v-si*u,si*v+co*u
    def grip(flat):
        n,x,k,t=forces(flat)
        return 1.5*max(abs(x)/n,abs(t)/k) if min(n,k)>1e-10 else 1e9
    # Sublevel sets are intervals, so a scalar search suffices within positive support.
    lo,hi=-.8,.8
    for _ in range(95):
        x=lo+(hi-lo)/3
        y=hi-(hi-lo)/3
        if grip(x)<grip(y):hi=y
        else:lo=x
    mu=grip((lo+hi)/2)
    # A piecewise linear objective attains its minimum at a sign change,
    # intersection of absolute tangents, or a binding friction constraint.
    def faces(flat):
        n,x,k,t=forces(flat)
        return (x,t,x-t,x+t,.4*n-x,.4*n+x,.4*k-t,.4*k+t)
    candidates=[x/(x-y) for x,y in zip(faces(0),faces(1)) if abs(x-y)>1e-10]
    torque=min((max(abs(w) for w in forces(q)[1::2]) for q in candidates if grip(q)<.60000001),default=math.inf)
    return mu,torque*N/math.hypot(1,grade)*R*.001*1.5/2,fall
results=list(csv.DictReader(Path(sys.argv[1]).open()))
for r in results:
    k=(r['layout'],r['contact'])
    d,g,h,sign=[float(r[s])for s in ('diameter_mm','adverse_grade','signed_step_mm','nose_sign')]
    data=[point(*k,d,g,h,sign,x,y) for x in (-24,0,24) for y in (0,1)]
    mu,limit,sag=map(max,zip(*data))
    assert abs(mu-float(r['mu_unlimited_torque']))<1e-6 and abs(sag-float(r['sag_mm']))<1e-6,(r,mu,sag)
    if r['wheel_Nm_mu60']:assert abs(float(r['wheel_Nm_mu60'])-limit)<1.e-5
    else:assert math.isinf(limit)
    if k==('short','circle') and g==.02 and d==200:
        print('short D200',h,'nose'if sign==1 else 'tail',round(mu,5),'Nm at .60',round(limit,4),'kg ceiling at 24.5824 same CG',round(111.89317*24.5824/limit,2)if math.isfinite(limit)else 'grip fails')
print(len(results),'rows, six CG / axle cases each')

