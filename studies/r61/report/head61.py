"""R61 visual geometry and restraint. Pass the L37 table directory, then optionally the original L37 geometry directory."""
import csv, hashlib, io, math, sys, zipfile
from pathlib import Path
def pinned(root,name,digest):
    raw=(root/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest: raise ValueError(name)
    return raw

def rows(name,digest):
    return list(csv.DictReader(io.StringIO(pinned(Path(sys.argv[1]),name+'.csv',digest).decode())))

P=rows('stock37','c872b9d365ea43fce517e0b38321c668d760586e23eb9a2436cc17db501784a5')
V=rows('displ37','ef463f287f68cf5c9925b91ab6612611562a20f404aa70b691e28ad739cc0028')
D=rows('drivers37','6064ea6121f55873cf40e1649ccf0322b82664249390bfa17a46eb7fadf65079')
W=rows('withdraw37','8b078e5ebf6341ea0e453c4d8dd7177356820a5ae122e94f2ea6fd5a5ae8f916')
R=[p for p in P if p['id'].startswith('R5_')]
assert len(R)==2 and len(P)==len(V)==6
for p in P:
    v,=[r for r in V if r['id']==p['id']]
    dv=float(p['after'])-float(p['before'])
    assert abs(dv*.00127-float(p['delta_g']))<1e-6
    assert abs(float(v['delta'])-dv)<1e-5
    assert abs(float(v['mesh'])-(dv if p in R else float(p['after'])))<.01
def totals(items,k):return sum(float(p[k]) for p in items)
m=totals(R,'delta_g')
print('Solid density sensitivity, rotating %.4f g, fixed %.4f g, net %.4f g' % (m,totals(P,'delta_g')-m,totals(P,'delta_g')))
# Prior B36 rotating share 0.5, az -10, el 0. Bgaze36.csv SHA256
# 0fca4708f9d50a53e9b6e91630c14b741989af134c953767b8c2b8555eedeb2e
M=3.1601686256804764
x,y=M*.7845824800139002,M*(-.47873926947439216)
p=math.hypot(x+totals(R,'mx')/1000,y+totals(R,'my')/1000)
print('One inherited gaze pose, calculated first moment estimate %.4f -> %.4f kg mm' % (math.hypot(x,y),p))
print('At this pose, challenge horizontal inertial torque %.4f Nm' % ((p+.25*170+M+m/1000+.25+1.1152)*.001*4.5*math.sqrt(2)*9.81))
for r in ['1.75','3.4','8']:
    sub=[a for a in D if a['R']==r]
    assert len({a['fastener'] for a in sub})==len(sub)==8
    print(f"Driver radius {r} mm, {sum(a['block']=='1' for a in sub)}/8 blocked")
assert len(W)==16 and all(float(r['mm'])==0 and r['reached']=='0' for r in W)
print("Unreleased panel trials stop at 0 mm: 16/16. A mesh contact need not penetrate.")
G=rows('guided37','53c5b56e4b9328ab523dfb03162c397b7854d66b66c48a0f1c34bb1a373ea524')
assert len(G)==420
for side in ('L','R'):
    tests=[q for q in G if q['panel'].endswith('_'+side)]
    contacts=[q for q in tests if int(q['contacts'])]
    print('Guided sample %s, contacts on %d of %d rows, affected: %s' % (side,len(contacts),len(tests),sorted({i for q in contacts for i in q['against'].split()})))
print("Recorded B36 successor L37 CAD witnesses. Optional source verification only.")
# All distances mm. Common volumes in cubic mm. Positions are probes, not permitted travel.
cases=[
 ('rail','keeper_0',96,-2,0,0,17.06703),
 ('rail','keeper_2',96,-2,0,0,9.25248),
 ('rail','cushion_0_1',96,-2,0,.70000,0),
 ('rail','cushion_0_1',96,0,.75,0,4.06097),
 ('S5_cap_175','R9_fore_cap',96,-2,0,1.75415,0),
 ('S5_cap_175','R9_fore_cap',96,-3,1.5,.73141,0),
 ('S5_cap_175','R9_fore_cap',96,-4,1.5,0,1.80593)]
for a,b,angle,y,z,g,v in cases:print(f"{a} vs {b} yaw {angle} y {y} z {z} gap {g:.5f} volume {v:.5f}")
print("At 1 mm out, 0.1 mm transverse bias into each left seal: front 45.41313, rear 11.53828 mm3 overlap")
print("Keep motion, support, panel service and printing on hold.")
if len(sys.argv)>2:
    import cadquery as cq
    cq.Shape._bool_op.__defaults__=(False,)
    def assembly(name,digest):
        raw=pinned(Path(sys.argv[2]),name+'.zip',digest)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            ids=z.read('order.txt').decode().splitlines()
            shapes=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
            assert len(ids)==len(set(ids))==len(shapes)==2474
            return dict(zip(ids,shapes))
    C=assembly('L37','0f0f70132300b3a664e5ef7fa383bd0bd259ccf357a32d6c692207238aeee007')
    B=assembly('B36','6316bf464390aaf319cba6ba543587c0fdc1570a66994aa4711f8008a222eeaa')
    assert set(C)==set(B)
    assert {k for k in C if abs(C[k].Volume()-B[k].Volume())>.01}=={r['id'] for r in P}
    for name,s in [('R5_panel_2',1),('R5_panel_6',-1)]:
        gauge=cq.Solid.makeCylinder(1,24,(-33,5+s*149,1006),(0,s,0))
        assert gauge.intersect(B[name]).Volume()<.0001
        assert 7.225<gauge.intersect(C[name]).Volume()<7.226
    def witness(q,b,g,v):
        assert abs(q.distance(C[b])-g)<.0001,(b,g)
        assert abs(q.intersect(C[b]).Volume()-v)<.0002,(b,v)
    for a,b,angle,y,z,g,v in cases:
        witness(C[a].rotate((0,0,0),(0,0,1),angle).translate((0,y,z)),b,g,v)
    for a,b,bias,v in [('front_L','AD_Guard_bond',-.1,45.41313),('rear_L','AD_Seal_2',.1,11.53828)]:
        pad=C['T8_U2_'+a]
        witness(pad,b,0,0)
        witness(pad.translate((0,1,0)),b,0,0)
        witness(pad.translate((bias,1,0)),b,0,v)
