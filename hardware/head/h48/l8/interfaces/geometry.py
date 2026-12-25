"""Offline geometric screens from the parked S30 body and C7B head. No device connections."""
import csv, hashlib, io, math, zipfile
from collections import Counter
from pathlib import Path
import cadquery as cq
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt

here=Path(__file__).resolve().parent
root=here.parents[4]
def load(archive,key,ids=None):
    with zipfile.ZipFile(archive) as z:
        if ids is None:
            ids=z.read(key+'.txt').decode().splitlines()
        solids=cq.Shape.importBrep(io.BytesIO(z.read(key+'.brep'))).Solids()
        return dict(zip(ids,solids,strict=True))

def report(name,rows):
    with (here/name).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

parts=root/'cad/parts.csv'
assembly=root/'cad/assembly.zip'
assert hashlib.sha256(parts.read_bytes()).hexdigest()=='a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'
assert hashlib.sha256(assembly.read_bytes()).hexdigest()=='ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc'
meta=list(csv.DictReader(parts.open()))
src=load(assembly,'assembly',[a['id'] for a in meta])
body={r['id']:src[r['id']] for r in meta if r['revision']!='L3'}
assert len(src)==2033 and len(body)==1257
eye=load(here.parent/'native/C7B.zip','installed')
assert len(eye)==801 and not set(eye).intersection(body)
def bounds(q):
    b=q.BoundingBox()
    return tuple(getattr(b,a+i) for i in ('min','max') for a in 'xyz')
def rays(objs):
    boxes={k:bounds(q) for k,q in objs.items()}
    ready={}
    def first(p,v,lo=1e-4,hi=100):
        l=gp_Lin(gp_Pnt(*p),gp_Dir(*v))
        u=[a+hi*b for a,b in zip(p,l.Direction().Coord())]
        low=list(map(min,p,u))
        high=list(map(max,p,u))
        hits=[]
        for k,b in boxes.items():
            if any(high[i]<b[i]-1e-5 or low[i]>b[i+3]+1e-5 for i in range(3)):
                continue
            if k not in ready:
                a=IntCurvesFace_ShapeIntersector()
                a.Load(objs[k].wrapped,1e-6)
                ready[k]=a
            a=ready[k]
            a.Perform(l,lo,hi)
            assert a.IsDone()
            if a.NbPnt():
                hits.append((min(a.WParameter(j+1) for j in range(a.NbPnt())),k))
        return min(hits,default=(None,'-'))
    return first

out=[]
audio=rays({k:q for k,q in (body|eye).items() if bounds(q)[5]>755 and bounds(q)[2]<870})
def trace(k,origin,d,offsets):
    for dy,dz in offsets:
        p=(origin[0],origin[1]+dy,origin[2]+dz)
        t,obj=audio(p,(d,0,0),hi=500)
        out.append(dict(path=k,x=round(p[0],4),y=round(p[1],4),z=round(p[2],4),direction_X=d,
                        first_surface=obj,travel_mm='' if t is None else round(t,4)))
for i in range(4):
    k='AD_3421_MEMS_'+str(i)
    b=bounds(body[k])
    d=1 if i<2 else -1
    p=(b[3 if d>0 else 0],(b[1]+b[4])/2,(b[2]+b[5])/2)
    trace(k,p,d,[(0,0)]+[(.4*math.cos(j*math.pi/4),.4*math.sin(j*math.pi/4)) for j in range(8)])
trace('speaker',(138.9,35,794),1,[(i,j) for i in range(-16,17,2) for j in range(-16,17,2) if i*i+j*j<=16*16])
trace('mute switch',(151.2,-35,794),1,[(0,0)])
trace('mic live lamp',(151.3,-35,807),1,[(0,0)])
report('aperture.csv',out)
print('Aperture samples',Counter((a['path'],a['first_surface']) for a in out))
disc=eye['H9_IR_privacy_disc']
pin=[eye['H9_IR_limit_pin_2x4_'+str(i)] for i in range(2)]
cq.Shape._bool_op.__defaults__=(False,)
def turn(q,ang):return q.rotate((0,0,1066.25),(1,0,1066.25),ang)
def volume(q):return sum(abs(t.Volume()) for t in q.Solids())
sh=[]
for deg in range(-95,4):
    t=turn(disc,deg)
    v=[volume(t.intersect(q)) for q in pin]
    sh.append(dict(rotation_deg=deg,pin0_mm3=round(v[0],7),pin1_mm3=round(v[1],7)))
report('shutter.csv',sh)
print('Pin clear', [a['rotation_deg'] for a in sh if not(a['pin0_mm3'] or a['pin1_mm3'])])
def rotate(v,yaw,tilt):
    x,y,z=v
    a,b=math.radians(yaw),math.radians(tilt)
    u=x*math.cos(b)-z*math.sin(b)
    return (u*math.cos(a)-y*math.sin(a),u*math.sin(a)+y*math.cos(a),x*math.sin(b)+z*math.cos(b))
def world(v,yaw,tilt):
    return tuple(a+b for a,b in zip((137,0,1054.7),rotate(v,yaw,tilt)))
# Lens surface is an entry datum, not a known entrance pupil. Ignore refraction.
no_lens={'H9_IR_lens_front','H9_GL_guard_PC'}
moving={k:q for k,q in eye.items() if k not in no_lens and k.startswith(('H9_GV_','H9_IR_')) and k!='H9_IR_lip' and bounds(q)[3]>=171.5}
fixed={k:q for k,q in eye.items() if k not in no_lens|set(moving) and bounds(q)[3]>160}
fixed_hit=rays(fixed)
assert 'H9_IR_privacy_disc' in moving and 'H9_S04_visor' in fixed
tx=math.tan(math.radians(52.5))
frames=[]
for shutter in (0,-92):
    near=rays(moving|{'H9_IR_privacy_disc':turn(disc,shutter)})
    for depth in [0,2,4,5]:
        local=(39.5-depth,0,0)
        paths=[]
        for i in range(-8,9):
            for j in range(-4,5):
                direction=(1,i*tx/8,j*tx*9/64)
                _,hit=near(world(local,0,0),direction,hi=50)
                paths.append((direction,hit))
        for yaw in (-10,0,10):
            for tilt in (-10,0,10):
                hits=Counter()
                p=world(local,yaw,tilt)
                for v,k in paths:
                    if k=='-':
                        _,k=fixed_hit(p,rotate(v,yaw,tilt),hi=80)
                    hits[k]+=1
                frames.append(dict(shutter_deg=shutter,pupil_inset_mm=depth,yaw_deg=yaw,tilt_deg=tilt,
                                   samples=len(paths),pass_count=hits['-'],disc_hits=hits['H9_IR_privacy_disc'],
                                   other_hits='|'.join(k+' '+str(n) for k,n in sorted(hits.items()) if k not in ('-','H9_IR_privacy_disc'))))
report('gaze.csv',frames)
print('Clear rays per pose',Counter((r['shutter_deg'],r['pupil_inset_mm'],r['pass_count']) for r in frames))
