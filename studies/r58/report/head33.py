"""L33 independent stationary and direct-drive screens. Run from report. Units kg, mm, N, s."""
from pathlib import Path
import csv,sys
from math import hypot,sqrt,cos,sin,radians,degrees,pi,asin
from itertools import combinations
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../L33')
def rows(name):
    with (root/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def check(a,b): assert abs(float(a)-float(b))<1e-6,(a,b)
def f(r,k):return float(r[k])

# Retire and insert only once. Use common L30 ledger reference, no imputed extras.
assembly=rows('assembly33')
for n in ('F','D2'):
    m=4.61267582388807+sum(f(r,'kg') for r in rows('replace33') if r['option']==n)
    ext=m+(.84 if n=='D2' else 0)
    for a,v in zip((i for i in assembly if i['candidate']==n),(m,ext,ext+1.129),strict=True):
        check(a['kg'],v)
    print(f'{n} bare {m:.6f} kg, incl controller allocation {ext:.6f} kg')

# F. At 30 mm radius the three surviving axial reactions are determinate.
# Each support's reaction uses the moment about the line through its two neighbors.
def settle(idx,lat=.25,vert=1,m=3.182,e=27.5):
    pts=[30*complex(cos(radians(i*60+30)),sin(radians(i*60+30))) for i in idx]
    V=m*9.81*vert
    H=m*9.81*lat
    M=V*e+H*(1130-980.7)
    forces=[]
    for k in range(3):
        u,a,b=pts[k:]+pts[:k]
        cross=lambda v,w:(v.conjugate()*w).imag
        forces.append((V*abs(cross(a,b))+M*abs(b-a))/abs(cross(u-a,b-a)))
    center=sum(pts)/3
    radii=[abs(p-center) for p in pts]
    shear=H/3+H*(e+abs(center))*max(radii)/sum(r*r for r in radii)
    axial=max(forces)
    # Annular kern radius (8^2+4^2)/(4*8) = 2.5 mm. Same local contact proxy as F.
    return axial*(1+29/2.5),axial+(axial*29+84*shear)/2.5
for row in rows('post'):
    ids=list(map(int,row['remaining'].split()))
    if len(ids)!=3:continue
    h,v={'static':(0,1),'inspection':(.25,1),'challenge':(4.5*sqrt(2),5.5)}[row['test']]
    m,e=(3.182,27.5) if row['case']=='allowance' else (4.8,70.71)
    check(settle(ids,h,v,m,e)[1],row['full_contact_N'])
sets=[settle(idx) for idx in combinations(range(6),3)]
print(f'F inspection: alternating {settle([0,2,4])[1]:.1f} N, adjacent {max(sets)[1]:.1f} N. Without 84 mm shear term {max(sets)[0]:.1f} N. Above 2 kN {sum(a>2000 for a,_ in sets)}/20.')

# D2. Motor-fault duration and brake delay are distinct parameters.
data=rows('stop33')
limit=pi/18
for r in data:
    I,w,T,t,B=(f(r,'inertia'),f(r,'rpm')*pi/30,f(r,'assist'),f(r,'ms')/1000,f(r,'trial'))
    free=w*t+T*t*t/(2*I)
    check(degrees(free),r['coast_deg'])
    if free<limit:check((I*w*w/2+T*limit)/(limit-free),r['required'])
    else:assert not r['required']
    if B>T:
        ang=(I*w*w/2+B*free)/(B-T)
        check(degrees(ang),r['stop_deg'])
        check(ang*T+I*w*w/2,r['work'])
    else:assert not r['stop_deg']
assert len(data)==720
sample=next(r for r in data if r['scenario']=='powered' and f(r,'rpm')==.25 and f(r,'ms')==25 and f(r,'trial')==22)
print(f"D2 {len(data)} stops. Sustained fault, 25 ms and 22 Nm: {f(sample,'stop_deg'):.3f} deg, {f(sample,'work'):.3f} J.")
I=f(sample,'inertia')
T=f(sample,'assist')-12
w=pi/120
t=.025
for B in (11,16.5,22):
    def reach(cut):
        # 12 Nm motor torque ends after cut seconds. Pose torque continues throughout.
        angle=w*t+(T*t*t+12*cut*(2*t-cut))/(2*I)
        spin=w+(T*t+12*cut)/I
        return angle+I*spin**2/(2*(B-T))
    lo,hi=0,t
    assert reach(lo)<limit<reach(hi)
    for _ in range(60):
        cut=(lo+hi)/2
        if reach(cut)>limit: hi=cut
        else:lo=cut
    print(f'At 0.25 rpm, 25 ms brake step, {B:g} Nm trial: 12 Nm fault cutoff by {1000*lo:.3f} ms for 10 deg.')

# Steel disc face and coil gauges. Spindle growth alone, no differential expansion credit elsewhere.
parts={r['id']:list(map(float,r['bounds'].split())) for r in rows('D2_parts')}
gap=parts['D_coil'][2]-parts['D_disc'][5]
check(gap,.35)
reserve=.05-(parts['D_rotor'][5]-parts['D_spindle'][2])*23e-6*20
gaps=rows('gap33')
for r in gaps:
    shift=abs(f(r,'axial'))+45*sin(radians(f(r,'cant')))
    assert int(r['in_range'])==int(shift<=.050001)
print(f'D2 gap {gap:.3f} mm, {sum(int(i["in_range"]) for i in gaps)}/{len(gaps)} in band. +20 K spindle only: {reserve:.5f} mm left, {degrees(asin(reserve/45)):.4f} deg allowable cant.')
r=next(r for r in rows('brake_path') if r['group']=='disc_M5' and f(r,'installed')==2 and f(r,'T')==22)
check(r['mean_shear_N'],22000/(2*38))
print(f"D2 two surviving M5 stations at 22 Nm: proxy {f(r,'mean_shear_N'):.2f} N, pure couple {22000/(38*sqrt(3)):.2f} N each. All release gates held.")
