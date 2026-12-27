# SPDX-License-Identifier: MIT
"""S66 compact wrist study, detached millimetre CAD. Neutral +X forward, +Y inboard.
Run python -B compact.py in a writable copy. Requires CadQuery 2.7.0.
All trajectories, loads and operating times are diagnostic counterexamples.
No actuation, field release, verified hardware or access to a real door.
The bar and lever have distinct integral roll cups. Do not combine those assemblies.
"""
import csv
import io
import itertools
import math
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import cadquery as cq
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box

C, L = 48., 56.
root = Path(__file__).resolve().parent

def box(x, y, z, X, Y, Z):
    return cq.Solid.makeBox(X-x, Y-y, Z-z, (x,y,z))

def cyl(x, y, z, r, h, d=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,(x,y,z),d)

def X(x,r,h):
    return cyl(C+x,0,0,r,h,(1,0,0))

def Z(z,r,h):
    return cyl(C,0,z,r,h)

def y(x,y,z,r,h):
    return cyl(x,y,z,r,h,(0,1,0))

def ring(x,r,h,bore,fn):
    return fn(x,r,h).cut(fn(x-.1,bore,h+.2))

def flip(q,s):
    return q if s==1 else q.mirror("XY")

def category(k):
    if k.startswith(("W_", "D_", "Y_pin", "Y_lock", "Y_spacer")):
        return "fixed"
    if k.startswith(("A_", "Y_brg", "R_lock", "R_spacer")):
        return "yaw"
    if k.startswith(("J_", "liner_")):
        return "jaw"
    return "roll"

def substance(k):
    if "_brg" in k:
        return "bearing allowance", .010
    if "spring" in k:
        return "spring space allowance", .006
    if k.startswith(("B_face", "liner")):
        return "elastomer",1180
    if k.startswith(("W_plate", "D_yoke", "J_slide", "T_cup", "B_cup")):
        return "Al",2700
    return "steel",7850

def kg(k,q):
    rate=substance(k)[1]
    return rate if rate<1 else q.Volume()*rate*1e-9

def spring(s,gap):
    return ring(-10-gap,3.7,20+2*gap,2.3,Z).translate((39,s*14,0))

@lru_cache(1)
def common_parts():
    # Reconstruct the S65 output plate and M4 gauge bores analytically.
    plate=y(0,-49.5,0,21.5,5.6).fuse(box(0,-49.5,-17.5,49,-43.9,17.5)).clean()
    for i in range(12):
        angle=math.radians(1+30*i)
        plate=plate.cut(y(17.75*math.cos(angle),-50,17.75*math.sin(angle),1.45,7))
    plate=plate.cut(y(0,-50,0,5.4,7))
    p={}
    fork=box(32,-43.9,-20,45,-30,20)
    ear=box(33,-34,13.5,C+1,0,20).fuse(Z(13.5,13,6.5)).cut(Z(13,5.05,8))
    for s in (-1,1):
        plate=plate.cut(y(39,-51,9*s,2.25,18))
        fork=fork.cut(y(39,-51,9*s,2,18)).fuse(flip(ear,s))
        p["D_M4_"+str(s)]=y(39,-49.5,9*s,2,16).fuse(y(39,-53.5,9*s,3.5,4)).cut(y(39,-53.6,9*s,1.5,2.1))
        p["Y_spacer"+str(s)]=flip(ring(13,6.7,.5,5.1,Z),s)
    p["W_plate"]=plate
    p["D_yoke"]=fork.clean()
    p["Y_pin"]=Z(-25,5,45).fuse(Z(20,8,4)).cut(Z(21,3,4))
    p["Y_lock"]=ring(-25,8,5,5,Z)
    p["Y_spacer_mid"]=ring(-8,6.7,16,5.1,Z)
    swivel=ring(-13,14,26,7.4,Z).cut(Z(-13.1,9.5,5.1),Z(8,9.5,5.1))
    p["A_stub"]=swivel.fuse(X(10,7,7),X(17,5,17)).clean()
    for i,(z,x) in enumerate([(-13,17),(8,24)]):
        p["Y_brg"+str(i)]=ring(z,9.5,5,5,Z)
        p["R_brg"+str(i)]=ring(x,9.5,5,5,X)
    p["R_spacer"]=ring(22,6.7,2,5.1,X)
    p["R_lock"]=ring(29,7,5,5,X)
    return p

@lru_cache(2)
def _neutral(bar):
    p=dict(common_parts())
    cup=ring(17,12,12,7.4,X).cut(X(16.9,9.5,5.1),X(24,9.5,5.1))
    cup=cup.fuse(ring(29,12,5,9.6,X))
    if bar:
        # Pad is integral with a different cup. Nose access requires removing
        # the pad: no in-place roll lock tool access is credited.
        support=box(C+28,-14,-20,C+36,14,20).cut(X(27,12,8))
        support=support.fuse(box(C+35,-7,-19,C+52,7,19),box(C+52,-18,-28,C+55,18,28))
        support=support.cut(X(34,8.5,22))
        p["B_cup"]=cup.fuse(support).clean()
        p["B_face"]=box(C+55,-18,-28,C+56,18,28)
        return p
    # Shared roll cup and crosshead. Relieve all four rear shoulder corners.
    web=box(C+28,-20,-35,C+34,20,35).cut(X(27,12,8))
    for s in (-1,1):
        web=web.fuse(flip(box(C+28,-20,31,C+43,20,37),s))
    for s in (-1,1):
        for t in (-1,1):
            relief=box(C+27,-21,25,C+35,-16,40)
            web=web.cut(flip(relief if t<0 else relief.mirror("XZ"),s))
        web=web.cut(cyl(C+39,14*s,-40,2,80))
        # Guides, nut and springs are reservations only. No threaded detail,
        # preload, handle capture, actuator or independent release is implied.
        p["F_post"+str(s)]=cyl(C+39,14*s,-42,2,79).fuse(cyl(C+39,14*s,37,3.5,4))
        p["F_nut"+str(s)]=ring(-42,3.7,5,2,Z).translate((39,14*s,0))
        p["F_springGauge"+str(s)]=spring(s,0)
    p["T_cup"]=web.fuse(cup).clean()
    shoe=box(C+35,-18,10,C+44,18,18).fuse(box(C+41,-10,5,C+71,10,18)).clean()
    shoe=shoe.cut(y(C+L,-11,0,14.5,22))
    for s in (-1,1):
        shoe=shoe.cut(cyl(C+39,14*s,9,2.1,12))
    liner=y(C+L,-10,0,14.5,20).cut(y(C+L,-11,0,13,22))
    liner=liner.intersect(box(C+L-16,-11,5,C+L+16,11,18))
    for s in (-1,1):
        p["J_slide"+str(s)]=flip(shoe,s)
        p["liner_"+str(s)]=flip(liner,s)
    return p

def articulated(q,group,yaw,roll):
    if roll and group in ("roll","jaw"):
        q=q.rotate((C,0,0),(C+1,0,0),roll)
    if yaw and group!="fixed":
        q=q.rotate((C,0,0),(C,0,1),yaw)
    return q

def model(yaw=0,roll=0,gap=0,bar=False):
    """Return named solids in wrist axes. Degrees, opening per shoe in mm."""
    p={}
    for k,q in _neutral(bool(bar)).items():
        group=category(k)
        sign=-1 if k.endswith("-1") else 1
        if gap and group=="jaw":
            q=q.translate((0,0,sign*gap))
        if gap and "spring" in k:
            q=spring(sign,gap)
        p[k]=articulated(q,group,yaw,roll)
    return p

def _write(name,header,rows):
    with (root/'out'/('compact_'+name+'.csv')).open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split()+["release"])
        for row in rows:
            writer.writerow([*row,0])

def _export(name,d):
    q=cq.Compound.makeCompound(list(d.values()))
    assert all(x.isValid() and len(x.Solids())==1 for x in d.values())
    stem=root/'exchange'/('compact_'+name)
    buf=io.BytesIO()
    q.exportBrep(buf)
    with ZipFile(stem.with_suffix('.zip'),'w',compression=ZIP_DEFLATED,compresslevel=7) as z:
        z.writestr('order.txt','\n'.join(d))
        z.writestr('assembly.brep',buf.getvalue())
    q.exportStep(str(stem.with_suffix('.step')))
    with ZipFile(stem.with_suffix('.zip')) as z:
        assert z.read('order.txt').decode().splitlines()==list(d)
        native=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    step=cq.importers.importStep(str(stem.with_suffix('.step'))).val().Solids()
    assert len(native)==len(step)==len(d) and all(t.isValid() for t in native+step)
    a=[x.Volume() for x in d.values()]
    err=max(abs(i-j.Volume())for i,j in zip(a,native))
    delta=max(abs(i-j)for i,j in zip(sorted(a),sorted(x.Volume() for x in step)))
    assert max(err,delta)<.01
    return [name,len(d),len(native),len(step),sum(a),err,delta]

def _bounds(q):
    bb=Bnd_Box()
    BRepBndLib.AddOptimal_s(q.wrapped,bb,False,False)
    return bb.Get()

def _near(q,t):
    return all(min(q[i+3],t[i+3])-max(q[i],t[i])>1e-6 for i in range(3))

def _vol(a,b):
    return sum(abs(s.Volume()) for s in a.intersect(b).Solids())

def _lever(yaw,roll,dx=0,diameter=25):
    return articulated(y(C+L+dx,-40,0,diameter/2,120),"roll",yaw,roll)

def _obstacle(p,bar):
    bd=_bounds(bar)
    return {k:v for k,q in p.items() if _near(_bounds(q),bd) and (v:=_vol(q,bar))>.001}

def _mass(p):
    # Same adverse retained wrist allowances as S65. Exclude old bridge,
    # P output and palm/jaws. This does not credit retirement of the PGE reserve.
    m=[(.06,40.,0),(.135,34.,0),(.55,93.,0),(.08,C+L,0)]
    for i in range(12):
        a=math.radians(1+30*i)
        m.append((.00089467,17.75*math.cos(a),17.75*math.sin(a)))
    m.extend((kg(k,q),q.Center().x,q.Center().z) for k,q in p.items())
    return (sum(v*x*.00980665 for v,x,z in m),sum(v*math.hypot(x,z)*.0003 for v,x,z in m))

def _replay():
    for dr in ('out','exchange'):
        (root/dr).mkdir(exist_ok=True)
    parts=[];native=[];loads=[]
    for bar in [False,True]:
        name='bar' if bar else 'lever'
        p=model(bar=bar)
        for k,q in p.items():
            parts.append([name,k,category(k),int(k in common_parts()),substance(k)[0],kg(k,q),*q.Center().toTuple(),q.Volume()])
        native.append(_export(name,p))
        print('native',native[-1],flush=True)
        g,a=_mass(p)
        for pitch in [0,3,5,10,20,30,45,52,55,60,75,90]:
            c,s=math.cos(math.radians(pitch)),math.sin(math.radians(pitch))
            for h,v in [(0,10),(0,22.2),(22.2,0),(22.2,10),(22.2,22.2)]:
                # Horizontal and downward comparisons add magnitudes, ignoring cancellations.
                # Yaw and roll neutral. Not a swept tilted grasp.
                t=1.5*(g*c+a+.001*(C+L)*(h*s+v*c))
                loads.append([name,pitch,h,v,g,a,t,5-t])
    _write('parts','variant id kinematic_group common material planned_kg local_X local_Y local_Z mm3',parts)
    _write('native','variant original brep step volume_mm3 max_native_delta_mm3 max_step_delta_mm3',native)
    _write('pitch','variant pitch_down_deg horizontal_N vertical_N neutral_gravity_Nm inertial_Nm absolute_demand_Nm margin_5Nm',loads)
    # For an aligned round lever the inner forward edge is x12,z5+g
    # relative to the bar center. Respect the first 7.5 mm of jaw travel.
    def free(g):
        return 12-math.sqrt(max(0,12.5**2-(5+g)**2))
    rate=188.6
    lo,hi=0.,.01
    for _ in range(45):
        t=(lo+hi)/2
        if rate*t>free(40*t):
            hi=t
        else:
            lo=t
    floor_speed=max(rate*(j/10000)/free(j/10000) for j in range(75001))
    samples=[]
    for dt in (0,.001,.002,.003,.004,.005,.010,.015,.020,.050):
        g=40*dt
        hits=_obstacle(model(gap=g),_lever(0,0,rate*dt))
        samples.append([dt,g,rate*dt,free(g),sum(hits.values()),len(hits),hi,floor_speed])
    _write('release','seconds open_per_jaw_mm normal_shift_mm opening_limit_mm overlap_mm3 hit_count first_geometric_contact_s min_rate_est_mm_s_each',samples)
    escape=[]
    for gap in [0,12]:
        p=model(gap=gap)
        for dx in [0,1,2,5,7,10,14,18,22,30,36,42]:
            hit=_obstacle(p,_lever(0,0,dx))
            escape.append([gap,dx,len(hit),sum(hit.values())])
    assert all(not n for gap,_,n,_ in escape if gap==12)
    _write('escape','gap_per_jaw_mm withdrawal_mm hit_count overlap_mm3',escape)
    print('release',hi,floor_speed,flush=True)
    # Fixed stages have one invariant self-check per variant. Avoid
    # repeating those pairs at other poses. Grip and spring stroke are
    # tested at closed and 12 mm opening independently.
    checks=[]
    for bar in (False,True):
        name='bar' if bar else 'lever'
        poses=[(0,0,0),(-45,0,0),(-45,30,0),(-46,30,0),(-60,30,0),(45,30,0),(60,30,0)]
        if not bar:
            poses+=[(0,0,12),(-40,30,12),(-45,-30,12),(-47,30,12),(45,30,12)]
        for yaw,roll,gap in poses:
            p=model(yaw,roll,gap,bar)
            bounds={k:_bounds(q) for k,q in p.items()}
            hits=[];n=0
            for k,l in itertools.combinations(p,2):
                if (yaw or roll) and category(k)==category(l) and "spring" not in k+l:
                    continue
                if _near(bounds[k],bounds[l]):
                    n+=1
                    v=_vol(p[k],p[l])
                    if v>.001:
                        hits.append((k,l,round(v,5)))
            test={} if bar else _obstacle(p,_lever(yaw,roll))
            key='B_cup' if bar else 'T_cup'
            checks.append([name,yaw,roll,gap,n,len(hits),sum(t[-1]for t in hits),str(hits),p[key].distance(p['W_plate']),p[key].distance(p['D_yoke']),'' if bar else sum(test.values())])
            print('check',checks[-1],flush=True)
    assert any(a[0]=='lever' and a[1]==-46 and a[5]>0 for a in checks)
    assert all(not a[5] for a in checks if a[1]==0)
    _write('fit','variant yaw_deg roll_deg stroke_mm close_pairs hits sum_mm3 collisions cup_plate_mm cup_fork_mm aligned_lever_overlap_mm3',checks)

if __name__=='__main__':
    _replay()

