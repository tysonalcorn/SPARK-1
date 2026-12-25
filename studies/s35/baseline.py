"""S35 parked integration study. No manufacturing or operational release."""
import csv,io,zipfile,hashlib,sys
import cadquery as cq
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
S,G,L,Q,OUT=map(Path,sys.argv[1:6])
OUT.mkdir(parents=True,exist_ok=True)
cq.Shape._bool_op.__defaults__=(False,)
def read(f):
    return list(csv.DictReader(f.open()))
def write(f,rows):
    with (OUT/f).open('w')as fp:
        w=csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def unzip(f,k):
    with zipfile.ZipFile(f)as z:
        return cq.Shape.importBrep(io.BytesIO(z.read(k))).Solids()
def pin(f,h):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h,f
def bbox(s):
    b=s.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def overlap(a,b):
    return np.max(np.maximum(a[:3]-b[3:],b[:3]-a[3:]))<-.00001
def fmt(v):return ' '.join('%.4f'%x for x in v)
def box(v):return cq.Solid.makeBox(*(v[3:]-v[:3]),tuple(v[:3]))
pin(ROOT/'cad/assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
pin(ROOT/'cad/parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
pin(S/'parts.csv','3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2')
pin(G/'cassette.zip','82694fde8993149f7defb7ff278d94758b27e00ad4fade7dbed8ae5bccdba7ed')
pin(G/'cassette.csv','a03965712b70c8e50040c43a8b8e279d01d687de9e9abca38505a82c470304c6')
pin(G/'carrier.csv','f100ce0e529bed0bdca0f07292bde6c6ece99f4a8230ff6241ba5f0bfc406b3b')
pin(L/'L10.zip','b353632a16d2678fda42d8750c3e96665c97f42b19309b169754a85fb5ab9e8d')
pin(L/'change.csv','efaa907ca0e45a5df58451fcbde4885929b19b69a351816334cda2caaa672d23')
pin(S/'Frame.zip','7a97346eeb1e2eb3e9ab9de279bc75ae19d8efa6a1f16b696847984e5729b3d3')
pin(S/'exchange.csv','b71a64afbd8d5bf6c9ec5da01381f1497ba583d6649bf663794e448e52bde52a')
old=dict(zip([r['id']for r in read(ROOT/'cad/parts.csv')],unzip(ROOT/'cad/assembly.zip','assembly.brep'),strict=True))
replace={x['id']for x in read(S/'exchange.csv') if float(x['delta_kg'])<=0}
frame=dict(zip([r['id']for r in read(S/'parts.csv')],unzip(S/'Frame.zip','Frame.brep'),strict=True))
body={k:q for k,q in old.items()if k not in replace}|frame
assert len(body)==1995
def sub(group):
    return dict(zip([r['id']for r in read(G/'cassette.csv')if r['view']==group],unzip(G/'cassette.zip',group+'.brep'),strict=True))
new=sub('seated')
for k in new:
    if 'trim_'+k in body:del body['trim_'+k]
del body['A60_case']
body.update(new)
assert len(body)==2029
drop={'IO14_S_camheadL','IO14_S_camheadR'}|{r['replaces'] for r in read(L/'change.csv')if r['replaces']}
for k in drop:del body[k]
with zipfile.ZipFile(L/'L10.zip')as z:
    head=dict(zip(z.read('parts.txt').decode().splitlines(),unzip(L/'L10.zip','parts.brep'),strict=True))
assert not head.keys()&body.keys()
body.update(head)
assert len(body)==2066

pin(Q/'station.zip','9687a0fd7013e5dfc8810e7debcb95ece929941226e51b1bd293c5a248bbbb35')
pin(Q/'station.csv','4dd0ada6b3bb4eadc4f2a2321481e914e866fe21ca58e2f6ac049423168ad7a5')
pin(Q/'hardware.csv','0a30a7fb04e60d95c316c77b83b2c051cdc444a4c569a870c570891429443ad9')
def view(name):
    return dict(zip([r['id']for r in read(Q/'station.csv')if r['view']==name],unzip(Q/'station.zip',name+'.brep'),strict=True))
ref=view('at_dock')
park=view('captured')
parts={r['id']:r for r in read(Q/'hardware.csv')}
sub36={k:ref[k] for k,v in parts.items()if v['scope']=='vehicle'}
external={k:ref[k] for k,v in parts.items()if v['scope'].startswith('cage')}
locks={k:park[k]for k,v in parts.items()if v['scope']=='park'}
assert len(sub36)==16 and len(external)==8 and len(locks)==2
pull={k:ref[k]for k in ('keeper','keeper_nut','fork','pin')}
cargo={r['id']for r in read(G/'carrier.csv')if r['scope']=='swap'}
panel={k for k in new if k.startswith(('T8_L1_leaf','T9_L1_leaf_'))}
latch={k for k in new if k.startswith(('gate_','gatebolt_','stop_front_'))}
assert len(cargo)==31 and len(panel)==9 and len(latch)==6
body.update(sub36)
assert len(body)==2076
def B(x,X,y,Y,z,Z):
    return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cyl(x,y,z,r,h,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,(x,y,z),axis)
def mass(q,rho):
    return abs(q.Volume())*rho*1.e-6
def addsolid(k,q,rho,family,role):
    q=q.clean()
    assert q.isValid() and len(q.Solids())==1,k
    q=q.Solids()[0]
    records.append(dict(id=k,role=role,kind=family,kg=round(mass(q,rho)*(-1 if role=='remove'else 1),7),center=fmt(q.Center().toTuple()),bounds=fmt(bbox(q)),release=0))
    if role=='vehicle':assert k not in body;body[k]=q
    elif role=='service':shop[k]=q
    if role!='remove':new35[k]=q
records=[]
shop={}
new35={}
X=(1,0,0)
for j,i in enumerate([-1,1]):
    x=i*62
    t=body.pop('tie'+str(i))
    rib='rib-0'+str(j)
    addsolid('tie'+str(i),t,2.81,'S33 tie','remove')
    addsolid(rib,body.pop(rib),2.70,'S30 slotted crossbar','remove')
    # Machined crossmember from one blank. Retain only the two outer seats,
    # not the slot nuts. Start with the exact S33 side pilots and drill envelopes.
    q=t.fuse(B(x-18,x+18,-76,76,208,228))
    for s,n in [(1,'L'),(-1,'R')]:
        y=60*s
        cy=104.5 if s>0 else -94.5
        foot=B(x-10,x+10,min(s*76,s*115),max(s*76,s*115),208,228)
        # Model a flat seat plus shallow relief for the indexing tooth.
        relief=B(x-3.3,x+3.3,cy-11,cy+11,226.55,229)
        q=q.fuse(foot.cut(relief))
        for tag,h,sk,nk in [('bracket',cy,rib+'_'+n+'_rail_M5',rib+'_'+n+'_rail_nut'),('runner',y,'B24_M5x10_'+n+str(j),'B24_nut_'+n+str(j))]:
            fast=body.pop(sk)
            addsolid(sk,fast,7.85,'prior bolt','remove')
            addsolid(nk,body.pop(nk),7.85,'prior nut','remove')
            # Keep actual head seat and drive. 8 more mm at bracket, 6 at runner.
            zmin=bbox(fast)[2]
            dz=8 if tag=='bracket' else 6
            q=q.cut(cyl(x,h,zmin-dz-2,2.5,24))
            fast=fast.fuse(cyl(x,h,zmin-dz,2.5,dz+.2))
            addsolid(f'{tag}_{i}_{n}',fast,7.85,'M5 extended gauge','vehicle')
    if i<0:
        # Completely enclosed receiver slot, open on both X faces for machining.
        q=q.fuse(B(x-18,x+18,-43,43,228,246))
        q=q.cut(B(x-19,x+19,-29.35,29.35,215.6,238.10))
    else:
        q=q.cut(B(x-19,x+19,-29.5,29.5,216,250))
        for s in [-1,1]:
            q=q.cut(cyl(56,36*s,207.5,4,25,X))
    addsolid('rear_receiver' if i<0 else 'front_saddle',q,2.7,'6061 T6511 billet','vehicle')
# Single removable service tongue. Rear keeper opposes pitch. The through opening
# has no blind end. The forward seat and two axial screws block pullout.
blade=B(-78,565,-29,29,216,238)
blade=blade.fuse(B(41,565,-29,29,237,248.70),B(80,100,-43,43,200,216),
                 B(100,565,-25,25,202,216),B(100,565,-42,42,219,248.70))
for s in [-1,1]:
    y=36*s
    blade=blade.cut(cyl(79,y,207.5,4.5,22,X))
    b=cyl(60,y,207.5,4,40,X).fuse(cyl(100,y,207.5,6.5,8,X))
    b=b.cut(cyl(104,y,207.5,3.5,5,X))
    addsolid('lock_'+str(s),b,7.85,'M8x40 12.9 gauge','service')
# Draw shoulder screws outside the fork. Front pair fixed pre-service.
# Rear pair installed only in the stationary captured state.
rearstops={}
for end,x0 in [('front',550),('rear',279)]:
    for side in [-1,1]:
        y0=side*25
        blade=blade.cut(cyl(x0,y0,230.7,4,19))
        shoulder=cyl(x0,y0,248.7,7,24).cut(cyl(x0,y0,248.6,4.25,25))
        bolt=cyl(x0,y0,232.7,4,40).fuse(cyl(x0,y0,272.7,6.5,8)).cut(cyl(x0,y0,276.7,3.5,5))
        for typ,q in [('spacer',shoulder),('shank',bolt)]:
            key=f'{end}_{side}_{typ}'
            addsolid(key,q,7.85,'M8x40 or OD14 ID8.5x24 stop gauge','service')
            if end=='rear':rearstops[key]=shop.pop(key)
addsolid('tongue',blade,2.70,'6061 T6511 billet','service')
write('changes.csv',records)
print('net vehicle kg',sum(r['kg']for r in records if r['role']!='service'),'service kg',sum(r['kg']for r in records if r['role']=='service'),flush=True)
