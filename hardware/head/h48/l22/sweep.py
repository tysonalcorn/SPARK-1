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
D=native('vehicle')
B=native('bench')
mr={r['id']:r['scope'] for r in csv.DictReader(open('mass.csv'))}
F={k:q for k,q in D.items() if k not in mr or mr[k]=='body posts'}
assert len(D)==1951 and len(F)==1247 and len(B)==702
steps=[];wires={}
for stem in ['vehicle-parts','bench-parts','rotary','exit','seal']:
    names=Path(stem+'.txt').read_text().splitlines()
    A=cq.Shape.importBrep(stem+'.brep').Solids()
    E=cq.importers.importStep(stem+'.step').val().Solids()
    for k,a,b in zip(names,A,E,strict=True):
        v=vv(a)
        diff=max(abs(v-vv(r))for r in [b,D.get(k,B.get(k,a))])
        assert a.isValid()and b.isValid() and diff<.003,(k,diff)
        steps.append(dict(id=k,stem=stem,mm3=v,diff=diff,release=0))
        if stem=='rotary':wires[k]=a
save('exchange',steps)
print('step',len(steps),max(r['diff']for r in steps))
r={m['id']:m['group'] for m in csv.DictReader(open('L21-mass.csv'))}
upper={k:q for k,q in D.items()if r.get(k)=='upper' or k=='crown' or k.startswith('split')}
zmin=min(bb(q)[2]for q in upper.values())
fixed={k:q for k,q in D.items()if r.get(k)in ('guard','collar foot')}
zmax=max(bb(q)[5]for q in fixed.values())
print('limits',len(upper),zmin,zmax)
out=[]
def test(a,k,q):
    v=vv(q) if q.Solids()else 0
    out.append(dict(body=a,other=k,mm3=v,release=0))
    if v>1e-5:print('hit',a,k,v)
g=cz(0,0,977,1225,204)
guard=cz(0,0,954,979.7,56)
for k,q in upper.items():
    x,y,z,X,Y,Z=bb(q)
    if math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))>204:test('outside R204',k,q.cut(g))
    if overlap(bb(q),bb(guard)):test('case plus 1',k,q.intersect(guard))
for k,q in F.items():
    if bb(q)[5]>=977:
        test('R204',k,q.intersect(g));test('R209',k,q.intersect(cz(0,0,977,1225,209)))
obs=F|fixed|{k:q for k,q in D.items() if mr.get(k)=='vehicle' and k not in ('CRBS808VUU','TBM2G09413A')}
for rad,lo,hi,n in [(6.3,788,858,'shaft'),(16,858,894,'rotating leads'),(23.1,894,902,'driver'),(23.45,902,959.2,'rotor'),(42,959.2,980.7,'cap')]:
    q=cz(0,0,lo,hi,rad)
    for k,v in obs.items():
        if overlap(bb(v),bb(q)):test(n,k,q.intersect(v))
for k,q in wires.items():
    if k.startswith('upper'):test('port radius',k,q.cut(cz(0,0,858,984.7,16)))
save('clearance',out)
t=[]
for angle in list(range(0,1441,2))+list(range(1440,-1441,-2))+list(range(-1440,1,2)):
    d=math.radians((angle+22.5)%45-22.5)
    clearance=math.sqrt(23**2+51.5**2-2*23*51.5*math.cos(d))-3.55-2.84
    t.append(dict(index=len(t),angle=angle,modulo=angle%360,upper_min_vertical=round(zmin-zmax,6),closest_fastener_radial=round(clearance,6),hub_to_case=45.5-42,release=0))
save('turns',t)
print('turns',len(t),len(out))
p=(137,0,1054.7)
eye={k:q for k,q in B.items() if k.startswith(('H9_GV_','H9_IR_')) and not k.startswith(('H9_GV_EL_','H9_GV_AZ_','H9_GV_elevation_frame','H9_IR_lip','H9_IR_cheek_bar'))}
shield={k:q for k,q in B.items() if k.startswith(('H9_IR_lip','H9_GL_'))}
o=[]
for yaw,tilt in product([-10,0,10],repeat=2):
    t=lambda q:q.rotate(p,(137,1,1054.7),-tilt).rotate(p,(137,0,1055.7),yaw)
    for k,v in shield.items():
        narrow=0;hits=[]
        for j,s in eye.items():
            q=t(s)
            if not overlap(bb(v),bb(q)):continue
            narrow+=1
            h=vol(q.intersect(v))
            if h>1e-5:hits.append((j,round(h,6)))
        o.append(dict(yaw=yaw,tilt=tilt,part=k,moving=len(eye),tested=narrow,hits=len(hits),detail=str(hits),release=0))
        if hits:print('eye',yaw,tilt,k,hits[:2])
save('eye',o)
print('eye',len(o),sum(r['tested']for r in o),sum(r['hits']for r in o))
