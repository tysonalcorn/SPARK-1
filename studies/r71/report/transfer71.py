# SPDX-License-Identifier: MIT
"""S66 geometric rejection checks, not a control or operation design. Give the S66 out directory."""
import csv,sys,math
from pathlib import Path
p=Path(sys.argv[1])
def read(name):
    with (p/(name+'.csv')).open(encoding='utf-8-sig') as f:
        t=list(csv.DictReader(f))
        assert all(r['release']=='0' for r in t)
        return t
def close(lhs,rhs):
    assert abs(lhs-float(rhs))<1e-5,(lhs,rhs)
# First contact of the liner lip and the cylindrical lever in the wrist normal plane.
# The limiting lip is at (12,5), moving outward at u. The lever center advances at v.
a,b,R,v,u=12,5,12.5,188.6,40
K=v*v+u*u
P=a*v-b*u
Q=a*a+b*b-R*R
t=(P-math.sqrt(P*P-K*Q))/K
# Limiting ray through (a,b) tangent to the lever circle. Check within the available edge travel.
slope=(a*b-R*math.sqrt(Q))/(R*R-a*a)
touch=(a-b*slope)/(1+slope**2)
assert 0<touch*slope<R-b
for row in read('compact_release'):
    close(t,row['first_geometric_contact_s'])
    close(slope*v,row['min_rate_est_mm_s_each'])
print('Centered rigid contact %.4f ms, tangent speed ratio %.6f, admissible relative motion at 40 mm/s per jaw at most %.2f mm/s'%(1000*t,slope,u/slope))
# Constant prescribed moment, outside of any real door approval.
omega=math.radians(15.6)
disp=100/omega
print('Optimistic full-normal retreat at 100 mm/s requires radius <= %.3f mm. At 40 N maximum sustainable simultaneous moment %.4f Nm'%(disp,disp*.04))
tracks=read('tracks')
bounds=read('bound')
assert len(tracks)==40 and len(bounds)==160
fail=force=combined=0
summary={}
for r in tracks:
    W=float(r['W'])
    far=W+19.2-25
    near=far-560
    lever=r['kind']=='lever'
    m=22.2*(W+19.2)*(1 if lever else .69)-22.2*145*int(lever)
    close(m*.001,r['resistance_Nm'])
    close(near,r['r_min'])
    close(far,r['r_max'])
    close(m/near,r['max_N'])
    assert m/near>40
    force+=1
    if m/40>disp:combined+=1
    summary[(W,r['kind'])]=(m/near, m/40,far-m/40)
    s=int(r['s'])
    lat=(W+22)/2-42-s*float(r['Y'])
    d=int(r['d'])
    pos=float(r['X1'])-247
    radius=max(near,min(d*pos,far))
    close(radius,r['exit_r'])
    L=math.hypot(lat,d*radius-pos)
    close(omega*radius*L/lat,r['release_min_mm_s'])
    if omega*radius*L/lat>100:fail+=1
    for q in (x for x in bounds if x['id']==r['id']):
        yaw=math.radians(float(q['fixed_yaw_band_deg']))
        gap=(560+60*float(q['moving_s']))/math.cos(yaw)+2*lat*math.tan(yaw)
        close(far-gap,q['r_min_max'])
        close(m/(far-gap),q['force_floor_N'])
for (W,tool),(F,rmin,Dmax) in summary.items():
    print('%g mm / %s, halted peak %.3f N. Inner radius >= %.3f mm at 40 N, pivot span <= %.3f mm'%(W,tool,F,rmin,Dmax))
print('Above force screen %d/40. Exit deficit %d/40. Even granting any radius, simultaneous 40 N / 100 mm/s incompatible %d/40'%(force,fail,combined))
assert fail==36 and force==40
# The last bound applies only to a single station still furnishing the whole modeled
# moment immediately before release. Another load path could change that premise.
