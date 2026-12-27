# SPDX-License-Identifier: MIT
"""R61 G58 screening. Python 3.10+ with an optional CadQuery check. Units mm, N, Nm."""
from pathlib import Path
from math import cos, sin, pi, sqrt, hypot
from itertools import product
from hashlib import sha256
import csv, sys

D = (Path(sys.argv[1]) if len(sys.argv)>1 else Path('../G58/studies/g58'))/'results'
def pin(name):
    p = D/name
    print(sha256(p.read_bytes()).hexdigest(), name)
    return p
def read(name):
    with pin(name+'.csv').open() as stream:
        return list(csv.DictReader(stream))

inputs = 'base_states bridge bridge_checks mount systems brakes'
state, parts, checks, mount, systems, brakes = map(read,inputs.split())
B = {r['id']:list(map(float,r['bounds'].split())) for r in parts}
def mid(name,i=1):
    return abs(B[name][i]+B[name][i+3])/2
def props(tag):
    return [float(t[k]) for t in state if t['tag']==tag for k in 'kg x y z moving rx rz track'.split()]

# Infer the load arms from bearing and wheel planes.
L = mid('LF_bearing1')-mid('LF_bearing0')
e = mid('LF_wheel')-mid('LF_bearing1')
R = mid('LF_wheel',2)
pitch = mid('LF_wheel',0)+mid('LB_wheel',0)
load = hypot(1500,600)
outer = load+(load*e+250*R)/L
print('bearing span/overhang, conservative outer N, C0 ratio, tread torque Nm',
      L,e,round(outer,2),round(6550/outer,4),600*R/1000)
print('shaft into coupling, end washer clamp stand-proud',
      B['LF_couple'][4]-B['LF_shaft'][1],B['LF_wheel'][4]-B['LF_shaft'][4])
print('signal volume conflicts',[(t['key'],t['trial'],round(float(t['vol']),2)) for t in checks if int(t['clash'])])
for job in ('root driver late','outboard axle socket','axial cable R10','brake boss backing'):
    q = [r for r in mount if r['case']==job]
    print(job,'gauge intersections',sum(int(t['hits'])>0 for t in q),'of',len(q))

# Axle-summed upper bound at rear climbing phase. Ignore torque, track split and beam restriction.
# The lip force ratio derives from (s V + c F)*1.5 <= mu*(c V - s F).
print('31.75 gap at equal levels, geometric wheel drop mm',round(R-sqrt(R*R-(31.75/2)**2),4))
def drag_limit(x,z,r,h):
    # Max drag coefficient at 2% ascent for floor/edge 0.80/0.65, first-order pitch.
    c = 1-h/r
    s = sqrt(1-c*c)
    A = (176-x+24+(z-r)*h/pitch)/(pitch-r*s)
    C = (z-h)/(pitch-r*s)
    delta = (.65*c-1.5*s)/(1.5*c+.65*s)-.8/1.5
    return (.8/1.5+delta*A)/(1-delta*C)-.02
for tag in ('frozen','core70','bank_trim_plus2','core70_V2','core120_V2'):
    m,x,y,z,*_ = props(tag)
    w = 9.80665*m/hypot(1,.02)
    h,d = 12.7,.09
    c = 1-h/R
    s = sqrt(1-c*c)
    cx = x-24-(z-R)*h/pitch
    back = (176-cx+(z-h)*d)/(pitch-R*s)
    usable = (1-back)*.8/1.5+back*(.65*c-1.5*s)/(1.5*c+.65*s)
    ratio = (d-(1-back)*.8/1.5)/back
    lip = 1.5*(s+c*ratio)/(c-s*ratio)
    n = [int(t['paired']) for t in systems if t['tag']==tag and t['dr']=='1' and
         float(t['slope'])==.02 and float(t['h'])==6.35 and t['surface']=='dry_low']
    print(f'{tag} kg {m:.3f}, 6.35 dry_low source {n[0]}/27, 12.7 adverse rear '
          f'{back:.3f}, shortfall {w*(d-usable):.2f} N, lip mu required >= {lip:.4f}, drag limit {drag_limit(x,z,R,h):.5f}')
    if tag=='core70_V2':
        lo,hi = R,150
        for _ in range(35):
            r = (lo+hi)/2
            if drag_limit(x,z,r,h) >= .07:
                hi = r
            else:
                lo = r
        print('ideal V2 diameter crossing with CG fixed', round(2*hi,2))
        print('tire-only pod hits',[(q['key'],round(float(q['total']),1)) for q in mount
                                    if q['case']=='tire only' and int(q['hits'])])

# Separate longitudinal equilibrium for the G58 bridge, positive forward, 2% descent.
# Enumerate every choice of friction or torque limiting per wheel, solving each affine pair.
def test(tag):
    m,x,y,z,b,u,v,t = props(tag)
    w = m*9.80665/hypot(1,.02)
    target = .05*m*9.80665+.02*w
    limits = []
    yaw = []
    door = []
    for dx,dy,j in product((-24,0,24),(-24,0,24),(-2,0,2)):
        fraction = .5*(1+(y+dy)/t)
        vl = w*fraction
        def normal(p,left):
            fl = (153*vl+(w*(u+45)+p*(v-47))*b/m+47*left+j*1000)/pitch
            fr = (w*(x+dx+198)+z*p)/pitch-fl
            return fl,fr,vl-fl,w-vl-fr
        nr = normal(target,target*fraction)
        rf = target*(1-fraction)
        limits.append((max(0,rf-.2*nr[3]/1.5)*.075,min(rf,.2*nr[1]/1.5)*.075))
        # Static counterexample. Same grade, with 22.2 N applied at Y=-250, Z=1100.
        ext = 22.2
        left = .02*w*fraction+ext*(1-250/t)/2
        rf_need = .02*w+ext-left
        rb = normal(.02*w,left)[3]-1100*ext/pitch
        door.append((1.5*rf_need/rb,rb,rf_need,dx,dy,j))
        for torques in product((5.5,9.625),repeat=4):
            found = []
            for modes in product((0,1),repeat=4):
                def forces(p,l):
                    return [a*n if k else T/.075 for k,a,n,T in
                            zip(modes,(.6,.2,.6,.2),normal(p,l),torques)]
                def residual(p,l):
                    f = forces(p,l)
                    return p-sum(f),l-f[0]-f[2]
                a,h = residual(0,0)
                i,k = residual(1,0)
                r,s = residual(0,1)
                det = (i-a)*(s-h)-(k-h)*(r-a)
                p,l = (h*r-a*s)/det,(a*k-i*h)/det
                N = normal(p,l)
                if min(N)<5: continue
                f = forces(p,l)
                if all(q<=min(mu*n,T/.075)+1e-6 for q,mu,n,T in zip(f,(.6,.2,.6,.2),N,torques)):
                    found.append(abs((2*l-p)*t-p*(y+dy))/1000)
            if found: yaw.append(min(found))
    assert min(k[1] for k in door)>0
    print(tag,'RF lost, rear grip sufficient at mu 0.2/0.6', [sum(k[0]<=mu for k in door) for mu in (.2,.6)],
          'worst mu,normal,required force,dx,dy,j',tuple(round(k,3) for k in max(door)))
    row = next(q for q in brakes if q['tag']==tag and q['dr']=='1' and q['state']=='all4'
               and float(q['grade'])==.02 and float(q['muR'])==.2 and q['hot']=='0')
    assert len(yaw)==int(row['contact']) and abs(min(yaw)-float(row['min_abs_yawNm']))<1e-5
    print(f'{tag} passive valid {len(yaw)}/432, least yaw {min(yaw):.3f} Nm, '
          f'RF controlled target interval {max(lo for lo,_ in limits):.3f}..{min(hi for _,hi in limits):.3f} Nm, '
          f'right loss yaw floor at target {target*(t-y-24)/1000:.3f} Nm')
for label in ('core70','core70_V2'):
    test(label)

if '--cad' in sys.argv:
    import cadquery as cq
    solids = cq.Shape.importBrep(str(pin('bridge.brep'))).Solids()
    G = dict(zip(B,solids,strict=True))
    for key in ('LF','LB','RF','RB'):
        sign = 1 if key[0]=='L' else -1
        beam = G[key+'_plate']
        x = B[key+'_wheel'][0]+R
        gaps = []
        opposite = []
        for i in range(3):
            a = pi/2+2*pi*i/3
            probe = cq.Solid.makeCylinder(2,40,(x+40*cos(a),sign*162,R+40*sin(a)),(0,-sign,0))
            box = probe.intersect(beam).BoundingBox()
            gaps.append(round(162-max(abs(box.ymin),abs(box.ymax)),3))
            reverse = cq.Solid.makeCylinder(2,18,(x+40*cos(a),sign*185.3,R+40*sin(a)),(0,sign,0))
            b = reverse.intersect(G[key+'_outer']).BoundingBox()
            opposite.append(round(min(abs(b.ymin),abs(b.ymax))-185.3,3))
        print(key,'brake face to first solid at R40, inboard/outboard',gaps,opposite)
