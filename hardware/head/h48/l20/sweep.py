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
D=native('table')
F=native('tall-rejected')
assert len(D)==753 and len(F)==1225
M={r['id']:float(r['g'])for r in csv.DictReader(open('upper-source.csv'))}
v0=native('integrated')
mn={r['id']:r for r in csv.DictReader(open('mass.csv'))}
steps=[]
for stem in ['parts','wire-reserve','adapter']:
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
saved=[]
for k,q in D.items():
    if k in mn:
        g=float(mn[k]['mass_g']);role=mn[k]['group']
    elif k.startswith(('N9_fixed','G2_','N9_door','N9_insert','N9_cap','N9_rivet')):
        role='guard';g=M[k]
        if k.startswith('N9_fixed'):g=vv(q)*.00127
    else:role='upper';g=M[k]
    z=bb(q)[2]
    saved.append(dict(id=k,role=role,g=round(g,6),zmin=round(z,6),zmax=round(bb(q)[5],6),release=0))
save('all-mass',saved)
from collections import Counter
s=Counter()
for r in saved:s[r['role']]+=r['g']
print(s)
print('on receiver',sum(v for k,v in s.items()if not k.startswith('bench')),'table',sum(v for k,v in s.items() if k.startswith('bench')and k!='bench boundary'))
moving={r['id']:D[r['id']]for r in saved if r['role']=='upper' or r['id']=='crown'}
fixed={r['id']:D[r['id']]for r in saved if r['role'] in ['frame','guard','collar foot','bench rail']}
print('z gate',min((bb(q)[2],k)for k,q in moving.items()),max((bb(q)[5],k)for k,q in fixed.items()))
# Validate radial and axial whole-turn bounds against the BREP. A co-rotating inner race is implicit.
zmin=min(bb(q)[2]for q in moving.values());zmax=max(bb(q)[5]for q in fixed.values())
assert zmin>zmax
# All six cap screw tails are inside the rotating bridge circle, well below the collar radius.
for k,q in fixed.items():
    if bb(q)[5]>969:
        assert vol(q.intersect(cz(0,0,969,977,56)))<1e-6,k
# Conservative whole-turn envelopes. Include the six M4 screw tails and cap as one cylindrical body.
g=[]
for name,ri,ro,z,Z in [('lower flange',21,38,921.1,924.1),('bell',21,55.5,924.1,970),('cap',21,55.5,970,980.7),('M5 head circle',28.12,36.88,921.1,936.1)]:
    cyl=cz(0,0,z,Z,ro).cut(cz(0,0,z-1,Z+1,ri))
    for k,v in D.items():
        if k not in mn or mn[k]['group'] not in ['drive foot','race','frame','collar foot']:continue
        if k=='CRBF5515ATUU':continue
        if not overlap(bb(cyl),bb(v)):continue
        h=vol(cyl.intersect(v))
        g.append(dict(body=name,member=k,mm3=round(h,7),release=0))
        assert h<1.e-5
save('whole-turn',g)
print('whole turn',len(g))
# Four exact turns in each direction. Upper axial separation is invariant in rigid pure yaw.
t=[]
for angle in list(range(0,1441,2))+list(range(1440,-1441,-2))+list(range(-1440,1,2)):
    # inner M5 head OD8.76 vs fixed outer circle of screw heads and support bore.
    d=math.radians((angle+22.5)%45-22.5)
    clearance=math.sqrt(32.5**2+52.5**2-2*32.5*52.5*math.cos(d))-2*4.38
    t.append(dict(index=len(t),angle=angle,last_screen_deg=angle%360,upper_min_vertical=round(zmin-zmax,6),closest_fastener_radial=round(clearance,6),hub_to_fixed_rim_radial=77-55.5,release=0))
save('turns',t)
print('turns',len(t),min(r['closest_fastener_radial']for r in t))
