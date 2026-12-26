"""A36 upper output fault boundary. Pass L36 data directory. Optional second argument holds original STEP files."""
from pathlib import Path
from math import hypot, pi, sqrt, degrees
from csv import DictReader
from hashlib import sha256
import sys

DATA=Path(sys.argv[1])
def table(name):
    with (DATA/(name+'.csv')).open(encoding='utf-8',newline='') as f:
        return list(DictReader(f))

# Independent imports of the new plate, with the L36 density 2700 kg/m3.
plate=(.467500310839261,-18.079662107382024,2.425251107769262,.00594035669822575)
if len(sys.argv)>2:
    import cadquery as cq
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    from OCP.gp import gp_Ax1,gp_Pnt,gp_Dir
    for name,count,pin in [('plate36.step',1,'9bc4a47835fe737497d4f7d87e2216cba0adbc385146fe2e788e64e380d00190'),
                           ('joint36.step',74,'e9049c0ef2ba8f34dad72cd57fcc89aa9e6347b5572820f3a49f16a713720071')]:
        f=Path(sys.argv[2])/name
        assert sha256(f.read_bytes()).hexdigest()==pin
        parts=cq.importers.importStep(str(f)).solids().vals()
        assert len(parts)==count
        s,=[p for p in parts if p.Center().z>980 and p.Volume()>100000]
        props=GProp_GProps()
        BRepGProp.VolumeProperties_s(s.wrapped,props)
        J=props.MomentOfInertia(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)))*2.7e-12
        assert all(abs(a-b)<1e-8 for a,b in zip((s.Volume()*2.7e-6,s.Center().x,s.Center().y,J),plate))

mass={r['name']:float(r['kg'])for r in table('moments36')}
items={r['id']:r for r in table('spin32')}
shift=table('shift36')
assert len(set(r['id'] for r in shift))==len(shift)==606
assert sum(r['change']=='offset' for r in shift)==588
assert [r['id'] for r in shift if r['change']=='replace']==['roof']
dx,dy=-33.,5.
kg=mx=my=J=0.
for r in shift:
    k=r['id']
    if k.startswith('mount_M4_'):
        continue  # detached upper boundary after complete loss of the spindle-roof connection
    a=items[k]
    m,x,y,j=(float(a[t])for t in ['kg','x','y','J'])
    if k=='roof': m,x,y,j=plate
    elif r['change']=='offset':
        assert (float(r['dx']),float(r['dy']))==(dx,dy)
        j+=m*(2*(x*dx+y*dy)+dx**2+dy**2)*1e-6
        x+=dx; y+=dy
    kg+=m; mx+=m*x; my+=m*y; J+=j
linked=mass['light_link']+plate[0]-float(items['roof']['kg'])
assert abs(linked-mass['A36_link'])<1e-8
print(f"Linked package {linked:.5f} kg, isolated upper after roof joint loss {kg:.5f} kg")
print(f"Neutral first moment ({mx:.4f},{my:.4f}) kg mm, polar inertia {J:.7f} kg m2")
poses=table('poses32')
home,=[r for r in poses if r['az']==r['el']=='0']
assert len(poses)==25
def mom(r,key):
    return float(r['kg'])*float(r[key])
out=[]
for r in poses:
    x=mom(r,'x')-mom(home,'x');y=mom(r,'y')-mom(home,'y')
    j=J+float(r['J'])-float(home['J'])+2*(x*dx+y*dy)*1e-6
    out.append((hypot(mx+x,my+y),j))
p=max(q[0] for q in out); I=min(q[1] for q in out)
print(f"Gaze envelope {p:.4f} kg mm, e={p/kg:.4f} mm, lower J={I:.7f} kg m2")
holes=table('holes36')
radius=[hypot(float(i['x']),float(i['y']))for i in holes if i['upper'].startswith('topflat_')]
assert len(radius)==8 and max(abs(86-r) for r in radius)<1e-5
clamp={r['id']:list(map(float,r['box'].split())) for r in table('light_parts')}
gap=clamp['carrier'][2]-clamp['Cobot90'][5]
print(f"Driver reservation axial gap {gap:.2f} mm, no credit to upstream brake after detachment")
# Unrestrained rotation about the nominal axis, no friction or holding credit after failure.
# The load is a continuous adverse acceleration screen, not a measured shock waveform.
w=pi/60; angle=pi/18
for case,dm,rad,mis in [('build',.05,120,.5),('challenge',.25,170,1)]:
    mass=kg+dm
    first=p+dm*rad+mass*mis+1.1152
    T=first*4.5*sqrt(2)*9.81/1000
    time=2*angle/(w+sqrt(w*w+2*T*angle/I))
    print(f"{case}: {first:.4f} kg mm, adverse {T:.4f} Nm, unrestrained 10 deg at {1000*time:.2f} ms")
    for lag in [.03,.04,.06]:
        remaining=angle-w*lag-.5*T*lag*lag/I
        B=(.5*I*w*w+T*angle)/remaining if remaining>0 else float('inf')
        print(f"  Independent output brake after {lag*1000:.0f} ms requires {B:.3f} Nm, equivalent {B/.086:.1f} N at 86 mm")
    load=mass*5.5*9.81
    print(f"  Single axial pad at 0.7 mm gap and 0.5 mm linear stroke {2*load*(1+.7/.5):.1f} N, residual 0.3 mm before tilt")
for rating in (4.4,6):
    maxdist=angle-(.5*I*w*w+T*angle)/rating
    latest=2*maxdist/(w+sqrt(w*w+2*T*maxdist/I))
    cap=(rating*(angle-w*.03)-.5*I*w*w)/(angle+.5*rating*.03**2/I)-T
    print(f"Challenge, hypothetical {rating:.1f} Nm upper brake: last ideal step {1000*latest:.2f} ms, 30 ms extra torque budget {cap:.3f} Nm")
# Integrate acceleration over the full stop via the brake impulse centroid.
# Brake grows linearly from zero to plateau b in dt, beginning at lag l.
def full_travel(j,a,b,l,dt=.01):
    if b<=a: return float('inf')
    end=(j*w+b*(l+dt/2))/(b-a)
    # Cases here stop after the full ramp has completed.
    assert end>=l+dt
    return degrees(w*end+(a*end**2-b*((end-l-dt/2)**2+dt**2/12))/(2*j))

loaded=[r for r in table('loads36') if r['model']=='A36' and r['case']=='challenge']
assert len(loaded)==3
for key,data in [('separated',[(I,T)]),('bounded',[(float(q['J']),float(q['assist_Nm'])+.65) for q in loaded])]:
    for b in (4.4,6):
        a0,a1=0.,.1
        def maximum(l):return max(full_travel(j,a,b,l) for j,a in data)
        for _ in range(48):
            mid=(a0+a1)/2
            if maximum(mid)<=10:a0=mid
            else:a1=mid
        print(f"  10 ms ramp {key}, {b} Nm: at 20 ms lag {maximum(.020):.3f} deg, latest onset {1000*a0:.2f} ms")
print("Uncontained 4.95 Nm drive + challenge torque exceeds 6 Nm at all bearing splits.")
assert min(float(q['assist_Nm'])+4.95 for q in loaded)>6
for b in (4.4,6):
    lo,hi=0.,4.95
    for _ in range(48):
        mid=(lo+hi)/2
        if max(full_travel(float(q['J']),float(q['assist_Nm'])+mid,b,.020) for q in loaded)<=10:lo=mid
        else:hi=mid
    print(f"  At 20 ms lag and 10 ms build to {b} Nm, maximum intact persistent drive contribution {lo:.3f} Nm")
# Optional CAD only. Signed translation after positive yaw. X and Y horizontal, positive Z upward.
samples=[(96,0,0,1.58213,0),(96,-3,-1.5,1.45868,0),(96,-3,0,0,.00799),(96,-3,1.5,0,7.42431),(98,-2,0,0,1.22808)]
if len(sys.argv)>2:
    import io,zipfile
    cq.Shape._bool_op.__defaults__=(False,)
    f=Path(sys.argv[2])/'A36.zip'
    assert sha256(f.read_bytes()).hexdigest()=='55424310cfa5fd1b8f1da4eaf5503c525a8f87cfb2d453b4444ae3b44db6b667'
    with zipfile.ZipFile(f) as z:
        names=z.read('order.txt').decode().splitlines()
        model=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
        assert len(names)==len(model)==2474
        a=model[names.index('S5_cap_175')]
        b=model[names.index('R9_fore_cap')]
    for angle,y,z,d,v in samples:
        p=a.rotate((0,0,0),(0,0,1),angle).translate((0,y,z))
        assert abs(p.distance(b)-d)<.0001 and abs(p.intersect(b).Volume()-v)<.0001
    # Isolated staging. Defer the translated group except CP floor fasteners and bare standoffs.
    later={r['id'] for r in shift if r['change']=='offset'}
    early={k:v for k,v in zip(names,model) if k not in later or k.startswith(('H9_CP_floor','H9_CP_leg'))}
    box={k:v.BoundingBox() for k,v in early.items()}
    count=0
    for h in holes:
        k=h['upper']
        if not k.startswith(('mount_M4','topflat')):continue
        assert box[k].zmin<980.699 and h['kind']=='upper flush'
        count+=1
        x,y=float(h['x']),float(h['y'])
        tool=cq.Solid.makeCylinder(1.85,120,(x,y,984.48))
        for n,r in box.items():
            if n==k or r.zmax<984.48 or r.zmin>1104.48:continue
            if r.xmax<x-1.85 or r.xmin>x+1.85 or r.ymax<y-1.85 or r.ymin>y+1.85:continue
            assert tool.intersect(early[n]).Volume()<1e-5
    assert count==14
print("Recorded 14 upper M4 tools clear in isolated staging. Optional source geometry verifies these.")
print("Recorded S5_cap_175 to R9_fore_cap CAD witnesses. Optional source geometry verifies these.")
for angle,y,z,d,v in samples:
    print(f"  yaw={angle} deg, y={y}, z={z} mm, gap {d:.5f} mm, volume {v:.5f} mm3")
print("Detached axis is a conditional boundary only. No steady restraint rating or physical approval.")

