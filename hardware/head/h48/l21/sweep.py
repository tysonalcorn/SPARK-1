from core import *
import numpy as np
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def native(name):
    with zipfile.ZipFile(name+'.zip')as z:
        return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def vv(q):
    g=GProp_GProps();BRepGProp.VolumeProperties_s(q.wrapped,g,1.e-8)
    return abs(g.Mass())
D=native('head')
F={k:q for k,q in native('S43').items()if not k.startswith(('S43-','L20-'))}
assert len(F)==1247 and len(D)==715
steps=[]
for stem in ['parts','wire','adapter']:
    names=Path(stem+'.txt').read_text().splitlines()
    A=cq.Shape.importBrep(stem+'.brep').Solids()
    B=cq.importers.importStep(stem+'.step').val().Solids()
    for k,a,b in zip(names,A,B,strict=True):
        v=vv(a)
        diff=max(abs(v-vv(r))for r in [b,D.get(k,a)])
        assert a.isValid()and b.isValid() and diff<.003,(k,diff)
        steps.append(dict(id=k,stem=stem,mm3=v,diff=diff,release=0))
save('exchange',steps)
print('step',len(steps),max(r['diff']for r in steps))

r={m['id']:m['group'] for m in csv.DictReader(open('mass.csv'))}
upper={k:q for k,q in D.items()if r[k]=='upper' or k=='crown'}
assert len(upper)==590
zmin=min(bb(q)[2]for q in upper.values())
fixed={k:q for k,q in D.items()if r[k]in ('bridge','support','case','guard','collar foot','race')}
zmax=max(bb(q)[5]for q in fixed.values())
assert zmin-zmax>3.69
out=[]
def test(a,k,q):
    v=vv(q)
    out.append(dict(body=a,other=k,mm3=v,release=0))
    if v>1e-5:print('hit',a,k,v)
# Prove no modeled upper solid lies outside R204 at any z. Check conservative full cylinder against frozen shoulder.
g=cz(0,0,977,1225,204)
for k,q in upper.items():
    x,y,z,X,Y,Z=bb(q)
    if math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))>204:test('outside R204',k,q.cut(g))
for k,q in F.items():
    if bb(q)[5]>=977:
        test('R204',k,q.intersect(g));test('R209',k,q.intersect(cz(0,0,977,1225,209)))
for a,b,lo,hi,name in [(0,6.3,788,916.4,'stub'),(22.5,38,906.4,909.4,'seat'),(0,42,909.4,954,'spool'),(0,46,954,980.7,'cap'),(0,17.5,794,858,'slip body'),(0,19,858,906.4,'leads'),(0,22,792.5,794,'tabs')]:
    q=ring(a,b,lo,hi) if a else cz(0,0,lo,hi,b)
    for k,s in (fixed|F).items():
        if k=='CRBF5515ATUU' or not overlap(bb(q),bb(s)):continue
        test(name,k,q.intersect(s))
save('whole-turn',out)
print('swept',len(out),zmin,zmax)
# Four exact turns in each direction. Upper axial separation is invariant in rigid pure yaw.
t=[]
for angle in list(range(0,1441,2))+list(range(1440,-1441,-2))+list(range(-1440,1,2)):
    # inner M5 head OD8.76 vs fixed outer circle of screw heads and support bore.
    d=math.radians((angle+22.5)%45-22.5)
    clearance=math.sqrt(32.5**2+52.5**2-2*32.5*52.5*math.cos(d))-2*4.38
    t.append(dict(index=len(t),angle=angle,last_screen_deg=angle%360,upper_min_vertical=round(zmin-zmax,6),closest_fastener_radial=round(clearance,6),hub_to_stator_shoulder_radial=63.5-42,release=0))
save('turns',t)
print('turns',len(t),min(r['closest_fastener_radial']for r in t))
