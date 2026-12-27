# SPDX-License-Identifier: MIT
"""Independent kinematic bound on release or a stationary loss. Only a geometric screen.
Angles measured from the closed door. Assumes a rigid, upright, folded body.
"""
from math import radians, sin, cos, hypot, asin, degrees
import sys,csv
from pathlib import Path
def read(name):
    with (Path(sys.argv[1])/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def near(a,b):assert abs(float(a)-b)<1.e-5,(a,b)
points={(int(r['local_x_mm']),int(r['local_y_mm'])) for r in read('proof_points')
        if float(r['nearest_surface_mm'])>=.5 and float(r['local_z_mm'])==176}
assert len(points)==12
C=cos(radians(2)); S=sin(radians(2))
push=[];pull=[];contact=[];cases=set()
for q in read('proof_return'):
    W=float(q['W_mm']); A=int(q['open_deg'])
    s,d,m=[int(q[k]) for k in ('hinge_s','swing_d','travel_m')]
    X,Y=map(int,(q['local_x'],q['local_y']))
    cases.add((W,A,s,d,m,q['reveal']))
    assert (X,Y) in points and Y==264*m*s
    assert all((X-50*m*d,t*267)in points for t in (-1,1))
    # For either heading, the two companion points must stay out of the walls
    # at x=0, also at x=22 on pull. Bounds use the full 2 degree band.
    a,b=(-50,-50*C) if d==1 else (50*C,72)
    assert float(q['wall_from'])<a-531*S<=b+531*S<float(q['wall_to'])
    lower=3*C-50*S
    upper=W+22-531*C+50*S
    assert lower>0 and upper<W+19.2
    T=(A-12)/15.6+12/8
    hit=T-degrees(asin(22/upper))/8
    near(q['stopped_hit_by_s'],hit)
    contact.append(hit)
    if d==1:
        # The witness goes from x=0 to the far side. At some point its
        # projection normal to the leaf must be zero. It must then lie
        # beyond the swept tip radius L, or the leaf must hit it.
        L=W+19.2
        B=abs(X+11)
        old=L-upper-2*hypot(B,264)*S-60*T
        near(q['push_shortfall_mm'],old)
        # Tighter bound. Starting at x=0, add rotational motion first.
        # Rotation at the witness about the axle midpoint has separate x/y
        # bounds. Add the entire possible translation outside the norm.
        rot_x=B*(1-C)+528*S
        rot_y=264*(1-C)+2*B*S
        required=L-hypot(rot_x,upper+rot_y)
        assert required-60*T>old>0
        push.append((old,required-60*T,required/T,required/60-T))
    else:
        initial=float(q['staged_X_mm'])
        final_upper=initial+11*(1-C)+60*T-abs(X)*C+264*S
        near(q['staged_shortfall_mm'],22-final_upper)
        assert final_upper<22
        pull.append(22-final_upper)
assert len(cases)==64 and len(push)==len(pull)==32
print('Cases',len(cases),'with 12 rail points. Modeled contact deadlines after stop, nearest 0.001 s, %.3f to %.3f s.'%(min(contact),max(contact)))
print('Least push shortfall, source chord %.3f mm, component bound %.3f mm.'%(min(t[0]for t in push),min(t[1]for t in push)))
print('Least required translation speed %.3f mm/s or additional interval %.3f s beyond closer time at 60 mm/s.'%(min(t[2] for t in push),min(t[3] for t in push)))
print('Pull from staged release, best-case closure-plane deficit %.3f mm.'%min(pull))
print('Necessary conditions only. Faster motion cannot protect a stopped robot.')
lanes=read('lanes')
hits=read('halts')
assert len(lanes)==40 and len(hits)==840
blocked={q['case'] for q in hits if float(q['max_depth_mm'])>0}
assert blocked=={q['case']for q in lanes}
print('Stops inside closing sector on all',len(blocked),'aligned courses. Needed ideal open interval %.3f to %.3f s including setup.'%(min(float(q['plus_setup_s'])for q in lanes),max(float(q['plus_setup_s'])for q in lanes)))
