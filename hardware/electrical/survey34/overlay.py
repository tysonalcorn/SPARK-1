"""G35/L10-F overlay. Review input archives stay external and read only."""
import csv,sys,io,zipfile
from pathlib import Path
from bay import ROOT,hashed,fetch,bounds,box,cq,sep,write
from survey import outing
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
rows=[]
for idx,r in enumerate(get('mission')):
    for delta,extra in [(0,0),(added+.184+.150,1.3/.85),(added+.184+.150,1.3/.85+5)]:
        # Upper camera and first scanner already budgeted. No credit for replaced geometry.
        kg=float(r['kg'])+delta
        kind=r['kind']
        for duty,rooms,lifts,v in [('regular2a',12,1,2),('regular2b',12,2,1),('delayed2a',12,1,4),
                                    ('delayed2b',12,2,2),('delayed3a',8,0,2),('delayed3b',8,2,2),
                                    ('delay3plus30',8,2,2),('onestart',24,3,6),('export',24,3,6)]:
            if kind=='fixed' and duty not in ('onestart','export'):
                continue
            adverse=not duty.startswith('regular')
            a,w,t,data,drive=outing(rooms,lifts,v,kg,adverse,True,30 if adverse else 10,
                                    transfer=60 if duty=='export' else 0,extra_wait=30 if duty=='delay3plus30' else 0,
                                    aux=extra,scanners=2 if delta else 1)
            allow=float(r['dispatch_Wh'])
            rows.append([idx,kind,r['tier'],r['base'],r['credit'],r['margin_hardware_kg'],r['kg'],
                         delta,extra,duty,kg,drive,t,data,w,allow,allow-w,int(w<=allow)])
write(out,'integrated','G35_row0 kind tier base credit hardware_allow_kg original_kg add_kg aux_W duty kg drive_W min data_GB Wh dispatch_Wh margin_Wh energy_only',rows)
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
assert len(a)==2066
print('assembly',len(a),'kg',mass,added,flush=True)
mobile={r['id'] for r in case if r['scope']=='swap'}
shop={r['id'] for r in case if r['scope']=='shop'}
leaf=set(seated)-set(pinned)
assert len(leaf)==9 and len(mobile)>10
b={k:q for k,q in a.items() if k not in leaf}
b.update(pinned)
c={k:q for k,q in b.items() if k not in mobile|shop|{'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1'}}
c['support']=b['support']
assert len(c)==2021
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


# Each changed cassette solid against new sensors. Detect L10 changes that might overlap its neighbours.
for k in sorted(seated):
    test('seated_sensors',k,a[k],sense)
for k in sorted(leaf):
    test('leaf_sensors',k,gauge(a[k],0,355),sense)
for k in sorted(mobile|(shop-{'support'})):
    test('draw',k,gauge(b[k],0,405),c)
for name in ('face_1','face_-1'):
    for p in (0,3,6,10,15):
        omit={'face_1','face_-1','lead_1','lead_-1'}
        test('front_approach',name+'_'+str(p),gauge(b[name],p,325-bounds(b[name])[3]),b,omit)
        test('park_draw',name+'_'+str(p),gauge(b[name],p,405),c)
        test('park_closed',name+'_'+str(p),gauge(a[name],p),a,omit)
test('service','bed',box(45,650,-44,44,228,249),{k:v for k,v in a.items() if k not in leaf})
test('sensor_sweep','pack405',box(-108.11,533.11,-77.47,77.47,255,328.66),sense)
test('sensor_sweep','lead405',box(114,600.3,-55,62.55,362.05,377.95),sense)
write(out,'joined','stage id comparisons clashes contacts min_capped100_mm',checks)
write(out,'joined-pairs','stage id other distance_mm interference_mm3',contacts)
print('checks',len(checks),'contacts',len(contacts),'interferences',sum(r[3] for r in checks))
