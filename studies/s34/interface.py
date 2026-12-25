"""S34 cross-check. Optional original S33, G35 and L10-F studies on public S30."""
import csv,io,zipfile,hashlib,sys
import cadquery as cq
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
S,G,L,OUT=map(Path,sys.argv[1:])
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
bb={k:bbox(q)for k,q in body.items()}
def source(k):
    return 'L10'if k in head else 'G35'if k in new else 'S33'if k in frame else 'S30'
rows=[dict(n=i+1,id=k,source=source(k),bounds=fmt(bb[k]),mm3=round(q.Volume(),5))for i,(k,q)in enumerate(body.items())]
print(len(body),len(new),len(head),len(drop),flush=True)
write('seated.csv',rows)
test=[]
def screen(mode,key,q,active):
    a=bbox(q)
    targets=[n for n in active if overlap(a,bb[n])]
    conflicts=[]
    for n in sorted(targets):
        v=sum(abs(x.Volume())for x in q.intersect(body[n]).Solids())
        if v>.0001:conflicts.append(f'{n}={v:.5f}')
    test.append(dict(mode=mode,key=key,total=len(active),tested=len(targets),hits=len(conflicts),
                     detail=' '.join(conflicts),bounds=fmt(a),release=0))
whole=set(body)
seen=set()
for k,q in (new|head).items():
    seen.add(k)
    screen('seated',k,q,whole-seen)
print('seated',sum(r['tested']for r in test),sum(r['hits']for r in test),flush=True)
pinset=sub('pinned')
extra=set(pinset)-whole
assert extra=={'support','fork','pin','keeper','keeper_nut'},extra
for k in sorted(extra):
    body[k]=pinset[k]
    bb[k]=bbox(body[k])
panel={k for k in new if k.startswith(('T8_L1_leaf','T9_L1_leaf_'))}
assert len(panel)==9
for k in sorted(panel):
    for d in [1,8,20,60,180,300]:
        screen('cover withdrawal '+str(d),k,body[k].translate((d,0,0)),whole-panel)
active=whole-panel
for k in sorted(extra):
    screen('dock',k,body[k],active)
    active.add(k)
release={k for k in whole if k.startswith(('gate_','gatebolt_','stop_front_'))}
def cyl(start,axis,r,l):
    return cq.Solid.makeCylinder(r,l,start,axis)
for k in sorted(panel):
    if k.endswith('_M3'):
        a=bb[k]
        y,z=(a[1:3]+a[4:])/2
        screen('door bit',k,cyl((a[3]-1,y,z),(1,0,0),1.5,130),whole-{k})
screen('service table','landing',box(np.array([45,-44,228,650,44,249])),whole-panel)
for y in [-60,60]:
    screen('gate stem',str(y),cyl((142.6,y,233.5),(1,0,0),3,155),active)
    screen('gate draw',str(y),box(np.array([135,y-12,228,304,y+12,282])),active-release)
for k,start,r,l in [('stem',-90,1.5,102),('driver',-90,3,85.5),('socket',4.5,4.25,85.5)]:
    screen('keeper',k,cyl((157,start,283),(0,1,0),r,l),active-{'keeper','keeper_nut'})
for y,dy,dz in [(45,17.55,7.95),(-45,10,5)]:
    for gap in [0,3]:
        screen('plug exit',str(y)+' pad '+str(gap),box(np.array([114,y-dy-gap,370-dz-gap,325,y+dy+gap,370+dz+gap])),active-{'face_1','face_-1'})
# Every guide, portal and tray is retained. Positive volume excludes tangency.
move={r['id']for r in read(G/'carrier.csv') if r['scope']=='swap'}|extra-{'support'}
active-=release|move
for k in sorted(move):
    b=bb[k].copy()
    b[3]+=405
    screen('forward bound',k,box(b),active)
    for pad in [.25,1,2]:
        screen('growth '+str(pad),k,box(b+np.array([0,-pad,0,0,pad,pad])),active)
    z=bb[k].copy()
    z[5]+=600
    screen('vertical check',k,box(z),active)
for dz in [-.1,0,.1]:
    for dy in [-.2,0,.2]:
        for yaw in [-.30,-.25,-.2,0,.2,.25,.30]:
            q=body['floor'].translate((75,dy,dz)).rotate((232,dy,0),(232,dy,1),yaw)
            screen('75 floor yaw',f'z{dz} y{dy} a{yaw}',q,active)
write('cross.csv',test)
from collections import Counter
print(Counter(t['mode']for t in test if t['hits']))
