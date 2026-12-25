"""SPARK-1 | MIT. Inert gauge model. No manufacturing release."""
import argparse
import csv
import hashlib
import io
import zipfile
from pathlib import Path
import numpy as np
import cadquery as cq

ROOT=Path(__file__).resolve().parents[3]
Z=(0,0,1)
cq.Shape._bool_op.__defaults__=(False,)


def box(x,X,y,Y,z,T):
    return cq.Solid.makeBox(X-x,Y-y,T-z,(x,y,z))


def rod(x,y,z,T,r):
    return cq.Solid.makeCylinder(r,T-z,(x,y,z),Z)


def bounds(q):
    b=q.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)


def sep(a,b):
    return max(max(a[i]-b[i+3],b[i]-a[i+3]) for i in range(3))


def hashed(file,expect):
    assert hashlib.sha256(file.read_bytes()).hexdigest()==expect,file


def fetch(folder,arch,key):
    with (folder/'parts.csv').open() as f:
        rows=list(csv.DictReader(f))
    with zipfile.ZipFile(folder/arch) as f:
        solids=cq.Shape.importBrep(io.BytesIO(f.read(key))).Solids()
    pairs={}
    for r,q in zip(rows,solids,strict=True):
        assert max(abs(a-b) for a,b in zip(bounds(q),map(float,r['bounds_mm'].split())))<.001
        pairs[r['id']]=q
    assert len(pairs)==len(rows)
    return pairs,rows


def write(folder,k,header,rows):
    with (folder/(k+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split()+['release'])
        for row in rows:
            assert len(row)==len(header.split())
            w.writerow([round(float(x),7) if isinstance(x,float) else x for x in row]+[0])



import sys
z35,z10,s33,out=map(Path,sys.argv[1:])
assert __debug__ and not out.resolve().is_relative_to(ROOT)
out.mkdir(parents=True,exist_ok=False)
hashed(z35,'ace91fe417b19da2d2efdbbdc48cb73d66e7bbeff7c679ce37de10587480fe76')
hashed(z10,'3e0bdeae61ae7b94d68ad25b9199a332b2747e04c175472e3db7a5a7ba0867a6')
hashed(s33/'Frame.zip','7a97346eeb1e2eb3e9ab9de279bc75ae19d8efa6a1f16b696847984e5729b3d3')
hashed(s33/'parts.csv','3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2')
hashed(ROOT/'cad/assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
hashed(ROOT/'cad/parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
g=zipfile.ZipFile(z35)
h=zipfile.ZipFile(z10)
g0='studies/g35/results/'
h0='hardware/head/h48/l10/'


def get(name,z=g,p=g0):
    return list(csv.DictReader(io.StringIO(z.read(p+name+'.csv').decode())))


def bodies(z,member):
    return cq.Shape.importBrep(io.BytesIO(z.read(member+'.brep'))).Solids()


l10=get('design/change',h,h0)
lzip=zipfile.ZipFile(io.BytesIO(h.read(h0+'design/L10.zip')))
sense=dict(zip(lzip.read('parts.txt').decode().splitlines(),bodies(lzip,'parts'),strict=True))
assert len(sense)==63 and all(r['id'] in sense for r in l10)
lkeys={r['replaces'] for r in l10 if r['replaces']}
case=get('carrier')
mass=sum(float(r['kg'] or 0) for r in case if r['scope']=='swap')
assert abs(mass-5.905461)<1e-5
assert next(float(r['kg']) for r in case if r['id']=='A30')==4.5
added=sum(float(r['proxy_g'] or 0) for r in l10)*.001
assert abs(added-1.68158)<.00001
# Assembly is S30 + S33 + G35 seated, then the L10 sensor changes. Neck and arm studies excluded.
base,reg=fetch(ROOT/'cad','assembly.zip','assembly.brep')
s,_=fetch(s33,'Frame.zip','Frame.brep')
a={}
for r in reg:
    k=r['id']
    if r['module']=='03-battery' and not k.startswith(('B24_nut_','B24_M5x10_')):
        continue
    if k.startswith(('K29_','G30_')) or (k.startswith('C30_') and not k.startswith('C30_receiver_')):
        continue
    if k.startswith('G25_') and ('_M8_' in k or k.endswith('_cartridge')):
        continue
    if 'trim_'+k not in s:
        a[k]=base[k]
a.update(s)
assert len(a)==1995,len(a)
gzip=zipfile.ZipFile(io.BytesIO(g.read(g0+'cassette.zip')))
def view(name):
    keys=[r['id'] for r in get('cassette') if r['view']==name]
    return dict(zip(keys,bodies(gzip,name),strict=True))
seated=view('seated')
pinned=view('pinned')
for r in get('changes'):
    a.pop(r['s33'])
a.pop('A60_case')
a.update(seated)
for k in lkeys | {'IO14_S_camheadL','IO14_S_camheadR'}:
    a.pop(k)
assert not (set(sense)&set(a))
a.update(sense)
print('assembly',len(a),'kg',mass,added,flush=True)
mobile={r['id'] for r in case if r['scope']=='swap'}
shop={r['id'] for r in case if r['scope']=='shop'}
leaf=set(seated)-set(pinned)
assert len(leaf)==9 and len(mobile)>10
b={k:q for k,q in a.items() if k not in leaf}
b.update(pinned)
c={k:q for k,q in b.items() if k not in mobile|shop|{'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1'}}
c['support']=b['support']
limits={k:bounds(v) for k,v in (a|b).items()}
checks=[]
contacts=[]


def test(mode,label,q,env,omit=()):
    bb=bounds(q)
    n=conf=tangent=0
    near=100
    for k,v in env.items():
        if k in omit:
            continue
        n+=1
        gap=sep(bb,limits[k])
        if gap>100 or gap>max(4,near):
            continue
        d=q.distance(v)
        near=min(near,d)
        if d>.001 and gap>0:
            continue
        vol=sum(abs(t.Volume()) for t in q.intersect(v).Solids()) if gap<-.000001 else 0
        conf+=int(vol>1e-5)
        tangent+=int(vol<=1e-5 and d<.0001)
        if vol>1e-5 or d<.0001:
            contacts.append([mode,label,k,d,vol])
    checks.append([mode,label,n,conf,tangent,near])


def gauge(q,extra=0,x=0):
    i,j,k,I,J,K=bounds(q)
    return box(i,I+x,j-extra,J+extra,k-extra,K+extra)



assert len(a)==2066 and len(c)==2021
for name,L,W,H in [('48_15',257,122,87),('48_20',262,165.1,78.74)]:
    for extra in (0,4):
        x0=-108
        y=W/2+extra
        pack=box(x0-extra,x0+L+extra,-y,y,255-extra,255+H+extra)
        label=name+'_gap'+str(extra)
        test('old_pocket',label,pack,a,{'A30'})
        omit=set(seated)|set(pinned)
        test('new_pocket',label,pack,a,omit)
        test('new_sweep',label,gauge(pack,0,405),c,omit)
        test('new_sensor_sweep',label,gauge(pack,0,405),sense)
        test('studied_front_lead',label,box(x0+L, x0+L+92+405,-55,63,291,255+H+52+extra),c,omit)
for dim in ((123,83,25),(163,103,35),(117,42,124),(42,117,124)):
    L,W,H=dim
    test('UA_substitute','x'.join(map(str,dim)),box(-20-L/2,-20+L/2,-W/2,W/2,452,452+H),a,{'E25_UA'})

# Upright converter at 10 mm grid spacing inside a conservative torso cylinder.
# Include a controller service prism. Deliberately conservative AABB screening.
env={k:v for k,v in a.items() if k!='E25_UA'}
env['new_controller']=box(-101.5,61.5,-51.5,51.5,452,487)
limits['new_controller']=bounds(env['new_controller'])
lohi=np.array([limits[k] for k in env])
scans=[]
for W,D,H in [(140,52,184),(52,140,184),(117,42,124),(42,117,124)]:
    valid=[]
    for i in range(-150,151,10):
        for j in range(-150,151,10):
            if (abs(i)+W/2)**2+(abs(j)+D/2)**2 > 165**2:
                continue
            x,x1,y,y1=i-W/2,i+W/2,j-D/2,j+D/2
            near=lohi[(lohi[:,0]<x1)&(lohi[:,3]>x)&(lohi[:,1]<y1)&(lohi[:,4]>y)]
            for z in range(430,851-H,10):
                count=np.count_nonzero((near[:,2]<z+H)&(near[:,5]>z))
                valid.append((count,i,j,z))
    valid.sort()
    scans.append([W,D,H,len(valid),sum(r[0]==0 for r in valid),valid[0][0]])
    for count,i,j,z in valid[:3]:
        test('CD10_grid',f'{W}x{D}x{H}_at_{i}_{j}_{z}',box(i-W/2,i+W/2,j-D/2,j+D/2,z,z+H),env)
for z in (430,445,460):
    for width,depth,height in [(42,117,124),(52,140,184),(46,135,184)]:
        test('rear_DIN',f'{width}x{depth}x{height}_at_-130_0_{z}',
             box(-130-width/2,-130+width/2,-depth/2,depth/2,z,z+height),env)
# Relocate the evaluation heat-plate prism together with the converter.
for dx in (4,8,12):
    heat=box(-101.5+dx,61.5+dx,-51.5,51.5,452,487)
    test('shift_controller',str(dx),heat,a,{'E25_UA'})
    env['new_controller']=heat
    limits['new_controller']=bounds(heat)
    for x in (-127,-125,-123):
        test('shift_rear',f'{dx}_{x}',box(x-26,x+26,-70,70,430,614),env)
write(out,'grid','X Y Z points zero_aabb least_aabb',scans)
write(out,'gauges','stage id comparisons clashes contacts min_capped100_mm',checks)
write(out,'pairs','stage id other distance_mm interference_mm3',contacts)
print(len(checks),len(contacts))
