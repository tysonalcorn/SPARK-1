"""D narrow delta, separate exact G46 source and no wheel relocation."""
from base import *
from itertools import combinations,product
from collections import defaultdict
f=Path(sys.argv[1])
assert hashlib.sha256(f.read_bytes()).hexdigest()=='58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3'
z=zipfile.ZipFile(f)
get=lambda x:z.read('studies/g46/'+x)
def rows(k):return list(csv.DictReader(get('results/'+k+'.csv').decode().splitlines()))
base=zipfile.ZipFile(io.BytesIO(get('input/S46-full.zip')))
def load(keys,buf):
 V=cq.Shape.importBrep(io.BytesIO(buf)).Solids()
 assert len(keys)==len(set(keys))==len(V)
 return dict(zip(keys,V))
b=load(base.read('order.txt').decode().splitlines(),base.read('assembly.brep'))
p=load([q['id']for q in rows('side_pack')],get('results/side_pack.brep'))
ret=[r for r in read(I/'retired.csv')if r['module']=='08-shell']
assert len(ret)==16
d={k:v for k,v in b.items()if k not in p and k not in [t['cad_id']for t in ret]}
d.update({k:v for k,v in p.items()if not k.endswith('space')})
V={k:bb(v)for k,v in d.items()}
print('body',len(b),len(d),flush=True)
out={};checks=[]
def test(code,k,v,target):
 hits=[];a=bb(v)
 for j,q in target.items():
    if near(a,V[j]):
        m=v.intersect(q).Volume()
        if m>.001:hits.append(j+'='+str(round(m,4)))
 checks.append(dict(stage=code,key=k,pairs=len(target),hits=len(hits),other_mm3=' '.join(hits)))
def add(k,v):
 assert v.isValid()and len(v.Solids())==1,k
 test('seat',k,v,d|out);out[k]=v;V[k]=bb(v)
for s,l in [(1,'L'),(-1,'R')]:
 def orient(t):return t if s==1 else t.mirror('XZ')
 def blk(a):return orient(box(a))
 def wire():
    # OD14 service gauge. Two tangent 23 mm centreline quarters.
    v=cq.Vector
    a=v(-145,218,321);u=v(-167,218,321);m=v(-190,218,298)
    n=v(-190,218,269);o=v(-190,195,246);w=v(-190,148,246)
    r=23/math.sqrt(2)
    path=cq.Wire.assembleEdges([cq.Edge.makeLine(a,u),cq.Edge.makeThreePointArc(u,v(-167-r,218,298+r),m),cq.Edge.makeLine(m,n),
            cq.Edge.makeThreePointArc(n,v(-190,195+r,269-r),o),cq.Edge.makeLine(o,w)])
    return orient(cq.Solid.sweep(cq.Wire.makeCircle(7,a,(1,0,0)),[],path,True,False))
 k=l+'_cover-1';c=d.pop(k)
 test('unrelieved',l+'loom',wire(),{k:c})
 # Only the removable polymer cover is relieved, open at bottom for service.
 n=c.cut(blk([-203,169,195,-177,184,259]))
 assert 0<n.Volume()<c.Volume()
 add(k,n)
 add(l+'loom',wire())
 add(l+'guard',blk([-161,181,330,161,254,332]))
 # Finger-safe SB Mini pair envelope and isolated removable boot
 add(l+'mates',blk([-204,94,237,-176,148,255]))
 ring=blk([-202,170,234,-178,184,258]).cut(blk([-198,169,238,-182,185,254]))
 add(l+'gland',ring)
 for sign in [-1,1]:
    for y in [193,242]:
        # Provisional tab-centre reference. Actual F2 origins and wire directions absent.
        x=sign*113
        add(l+'flag'+str(sign)+str(y),blk([x-10,y-9,310,x+10,y+9,328]))
 test('rear_access',l+'mates',blk([-388,87,228,-173,148,264]),d|{j:t for j,t in out.items()if j!=l+'mates'})
 test('axial_demate',l+'mates',blk([-204,51,237,-176,94,255]),d|out)
 # Tray movement requires earlier cover removal, vehicle-side connector division and stow.
 test('early_service',l+'tray',blk([-165,177,205.1,165,505,333]),{j:t for j,t in d.items()if not j.startswith(l+'_')and not (j.startswith(l)and j.endswith('1290'))})
for k,v in out.items():assert v.Volume()>1
fn=str(P/'cad'/'D-overlay.step')
cq.Compound.makeCompound(list(out.values())).exportStep(fn)
gauge=cq.importers.importStep(fn).val().Solids()
assert len(gauge)==len(out)and all(t.isValid()and abs(t.Volume()-v.Volume())<.1 for t,v in zip(gauge,out.values()))
write('D_layout',[dict(key=k,bounds=raw(bb(v)),volume=v.Volume())for k,v in out.items()])
write('D_checks',checks)
for r in checks:
 if r['hits']:print(r)
adj=[]
def change(k,m,ctr):adj.append(dict(part=k,kg=m,x=ctr[0],y=ctr[1],z=ctr[2]))
change('remove placeholder',-20,[0,0,205])
for t in ret:change('remove '+t['cad_id'],-float(t['kg']),[float(t[k])for k in 'xyz'])
for t in rows('rack_mass'):change('saddle '+t['id'],float(t['kg']),[float(t[k])for k in 'xyz'])
for k in ['L_rail','R_rail','T8_L0_rear_L','T8_L0_rear_R']:
 for v,sign in [(p[k],1),(b[k],-1)]:
    change(('new 'if sign==1 else'old ')+k,v.Volume()*sign*(2.7 if k.endswith('rail')else 1.27)*1e-6,v.Center().toTuple())
for l in ['L','R']:
 k=l+'_cover-1'
 for v,sign in [(out[k],1),(p[k],-1)]:change(('new 'if sign==1 else'old ')+k,v.Volume()*sign*1.27e-6,v.Center().toTuple())
 change(l+'shield',out[l+'guard'].Volume()*1.27e-6,out[l+'guard'].Center().toTuple())
 change(l+'protected terminals and harness allowance',.25,out[l+'loom'].Center().toTuple())
# Explicitly cost mass without claiming that the A-C controller rack can coexist with H20.
for t in read(O/'mass.csv'):
 if t['case']=='A' and (t['key'].startswith(('cold','J','iGVD','DC24','support')) or t['key']in ['drive_fuses_STO_dump_precharge','drive_looms','wheel_restraints','hardware','service_plinth']):
    change(t['key'],float(t['kg']),[float(t[k])for k in 'xyz'])
change('upper isolation pair',.92,[0,0,420])
write('D_replacement',adj)
masses=[]
for r in rows('final_mass'):
 if r['pose']!='park'or r['scope']!='embedded':continue
 for hub in [0,-.128153497]:
    m=float(r['kg'])+sum(a['kg']for a in adj)+hub
    x,y,h=[(float(r['kg'])*float(r[k])+sum(a['kg']*a[k]for a in adj)+hub*u)/m for k,u in zip('xyz',[0,0,903])]
    masses.append(dict(shoulder=r['shoulder'],G46_kg=float(r['kg']),hub_adjust=hub,total_kg=m,x=x,y=y,z=h,margin110=110-m))
write('D_totals',masses)
print(masses)
