"""Cross-check S36 fixed-pack wheel interface, R37 choice and geometry constraints."""
from pathlib import Path
from math import hypot,radians,sin,cos,pi,sqrt
from itertools import product
import csv,hashlib,sys
s,o=map(Path,sys.argv[1:])
def rows(p):
    return list(csv.DictReader(p.read_text().splitlines()))
def emit(name,values):
    with (o/(name+'.csv')).open('w',newline='')as h:
        w=csv.DictWriter(h,values[0],lineterminator='\n')
        w.writeheader()
        for a in values:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in a.items()})
p=s/'installed.csv'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4e8cd04508dbd3688e48d14b34fbe828a74eb1c071c9432ab1129ca24ade765e'
scene=rows(p)
assert len(scene)==2233
live={r['id']:r['bounds']for r in scene if r['source']=='G37'}
d={r['id']:r['bounds']for r in rows(o/'adapter.csv')if r['view']=='unskinned'and r['id'] in live}
assert len(live)==20 and d==live
b=[list(map(float,r['bounds'].split()))for r in scene]
xy=[(x+8,y)for t in b for x in t[::3]for y in t[1::3]]
assert max(x for x,y in xy)-min(x for x,y in xy)==630
# For -2 to +2 degree yaw, bound each side over the *continuous* interval
# including all interior extrema of the support function. Keep y fixed.
from math import atan2
ap=[]
for err in [2,5]:
    lo,hi=radians(-err),radians(err)
    span=[]
    for x,y in xy:
        angles=[lo,hi]+[a for a in [atan2(x,y)+i*pi for i in [-1,0,1]]if lo<a<hi]
        span.extend(x*sin(a)+y*cos(a)for a in angles)
    for w,t in [(900,88),(900,89),(900,90),(815,90),(915,90)]:
        right=-18.15 if w==900 else 31.85
        leaf=900*cos(radians(t))+100*sin(radians(t))if w==900 else 0
        a=right+min(span)+w/2-50
        bmax=w/2-leaf-right-max(span)-50
        offset=(bmax-a)/2
        center=right+offset
        ap.append(dict(max_yaw_deg=err,opening=w,door_deg=t,initial_Y=right,prior_spare_mm=min(a,bmax),
            center_Y=center,spare_mm=(a+bmax)/2,plus_10_position_error_mm=(a+bmax)/2-10,
            plus_15_position_error_mm=(a+bmax)/2-15,outer_turn_radius_mm=max(hypot(*z)for z in xy),release=0))
emit('passage',ap)
# Fixed N40 uses an independent mass/offset challenge. No assumed measured
# S36 loaded weight, no reuse of N20 pack limits or architecture.
loads=[]
i=7360/247
for kg,y in product([80,90,100,110],[0,50,80]):
    W=kg*9.80665
    H=.70*W*(1+y/(.7*238+.3*171))/2
    L=.70*W-H
    for op,h,v in [('pivot',0,.238*radians(10)),('level',0,.06),('edge3',.003,.06),('edge635',.00635,.06)]:
        depth=.070-h
        arm=sqrt(.07**2-depth**2)
        need=1.5*(H*arm+.055*.07*W)
        T=need/(.167*i*.85)
        # Bounds on grip for all drag on either side. Separate from
        # torque and asymmetric flat stopping.
        c=.055*W/L
        mu=(arm+c*depth)/(depth-arm*c)
        X=(.3+.02*9.80665)*kg+22.2
        loads.append(dict(op=op,kg=kg,y_mm=y,left_N=H,right_N=L,rpm=v*30*i/(pi*depth),
         high_drag_Nm=need,proxy_high_Arms=T,proxy_margin_Nm=min(34,.167*i*.85*7.6)-need,
         minimum_eff=need/(.167*i*7.6),weak_drag_mu=mu,
         level_one_line_margin_N=.35*L-X,level_one_line_yaw_Nm=X*(.238+y/1000)+22.2*.31,
         release=0))
emit('fixture70',loads)
print('portal',ap[0])
print('S36 challenge',loads[-1])

# The casters may carry weight without taking any lateral moment. Test
# adverse sharing, including left/right side force, at 70 percent axle.
fault=[]
for kg,y,model in product([80,90,100,110],[0,40,50,55,60,80],['shared','drive only']):
    W=kg*9.80665
    H=.70*W/2*(1+y/(.7*238+(.3*171 if model=='shared'else 0)))
    L=.70*W-H
    depth=.06365
    arm=sqrt(.07**2-depth**2)
    N=1.5*(H*arm+.055*.07*W)
    force=(.3+.02*9.80665)*kg+22.2
    drag=.055*W/L
    tilt_mu=(arm+drag*depth)/(depth-arm*drag)
    fault.append(dict(model=model,kg=kg,y_mm=y,H_N=H,L_N=L,static_adhesion_035_N=L*.35,
        margin_N=L*.35-force,critical_y_mm=238*(.7-2*force/(.35*W)),
        yaw_Nm=force*(.238+y/1000)+22.2*.31,asym_Nm=N,asym_A=N/(.167*i*.85),
        min_gear_eta=N/(.167*i*7.6),weak_step_mu=tilt_mu,release=0))
emit('roll-transfer',fault)
