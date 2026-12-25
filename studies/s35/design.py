"""S35 CAD and service path replay."""
from baseline import *
def compose(files,group):
    # Stable numeric register. STEP/BREP supplies only original S35 and G36 study geometry.
    for name,ob in files:
        regs=[]
        for k,v in ob.items():
            regs.append(dict(view=name,index=len(regs)+1,id=k,bounds=fmt(bbox(v)),mm3=round(abs(v.Volume()),5)))
        group.extend(regs)
def export(views):
    rows=[]
    with zipfile.ZipFile(OUT/'structure.zip','w')as z:
        def put(k,b):
            p=zipfile.ZipInfo(k,(2026,12,25,0,0,0))
            p.external_attr=0o100644<<16
            z.writestr(p,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=8)
        for name,ob in views:
            c=cq.Compound.makeCompound(list(ob.values()))
            data=io.BytesIO()
            c.exportBrep(data)
            put(name+'.brep',data.getvalue())
            path=OUT/(name+'.step')
            c.exportStep(str(path))
            m=cq.importers.importStep(str(path)).val()
            assert len(m.Solids())==len(ob) and m.isValid()
            v=sum(abs(q.Volume())for q in m.Solids())
            print(name,len(ob),'reimport',v-sum(abs(q.Volume())for q in ob.values()),flush=True)
            assert abs(v-sum(abs(q.Volume())for q in ob.values()))<.2
            import re
            text=path.read_bytes()
            clean=re.sub(rb"FILE_NAME\(.*?\);",b"FILE_NAME('SPARK-1 S35','2026-12-25T00:00:00',('SPARK-1'),('SPARK-1'),'CadQuery','OCCT','');",text,count=1,flags=re.S)
            path.write_bytes(clean)
            assert cq.importers.importStep(str(path)).val().isValid()
            put(name+'.step',clean)
            path.unlink()
    compose(views,rows)
    write('views.csv',rows)
moving={k:body[k] for k in sorted(cargo)}|pull
vehicle_keys=set(body)
keepers=set(new35)&vehicle_keys
local={k:v for k,v in body.items() if k in keepers|set(sub36)|latch|cargo|set(new)|set(frame) and k not in panel}
lockset={'lock_-1','lock_1'}
closed={k:v for k,v in local.items() if k not in cargo|latch}
dock=local|shop|pull|external
captured=closed|rearstops|shop|external|locks|{k:q.translate((405,0,-.3)) for k,q in moving.items()}
export([('delta',new35),('entry',dock),('retained',captured)])
placed=body|rearstops|shop|external|pull|locks
bb={k:bbox(q)for k,q in placed.items()}
modules=[dict(index=j+1,id=k,bounds=fmt(bb[k]),origin=('S35' if k in keepers else 'G36' if k in sub36 else 'G35' if k in new else 'L10 sensor' if k in head else 'S33' if k in frame else 'S30'))for j,k in enumerate(body)]
write('seated.csv',modules)
test=[]
def screen(mode,key,q,active):
    a=bbox(q)
    targets=[n for n in active if overlap(a,bb[n])]
    conflicts=[]
    for n in sorted(targets):
        common=q.intersect(placed[n])
        v=sum(abs(x.Volume())for x in common.Solids())
        if v>.0001:conflicts.append(f'{n}={v:.5f}')
    test.append(dict(mode=mode,key=key,total=len(active),tested=len(targets),hits=len(conflicts),detail=' '.join(conflicts),bounds=fmt(a),release=0))
    if conflicts and len(test)<210:print('hit',mode,key,conflicts[:3],flush=True)
changed=(set(sub36)|set(new)|set(head)|keepers)&vehicle_keys
seen=set()
for k in sorted(changed):
    seen.add(k)
    screen('park',k,body[k],vehicle_keys-seen)
print('park',len(test),sum(r['tested']for r in test),sum(r['hits']for r in test),flush=True)
# Before rail and battery installation, prove access to crossmember screw axes.
for k in sorted(keepers):
    if k.startswith(('runner_-','runner_1','bracket_')):
        a=bb[k];x,y=(a[:2]+a[3:5])/2
        z=a[5]
        fixtures=keepers|{'tiebolt_'+u+'_'+str(t) for u in 'LR' for t in (-1,1)}
        screen('subassembly axis',k,cyl(x,y,z,3,140),fixtures-{k})
for k in sorted(panel):
    if k.endswith('_M3'):
        a=bb[k];y,z=(a[1:3]+a[4:])/2
        screen('leaf bit',k,cyl(a[3]-1,y,z,1.5,130,X),vehicle_keys-{k})
    for dx in [1,8,20,60,180,300]:
        screen('cover '+str(dx),k,body[k].translate((dx,0,0)),vehicle_keys-panel)
active=vehicle_keys-panel
# Conservative forward swept volumes of 5 uninterrupted regions of the tongue.
# Bounds deliberately refill the two bolt bores before lock installation.
for i,(x,y,z,X1,Y1,Z1)in enumerate([(-78,-29,216,565,29,238),(41,-29,237,565,29,248.7),
 (80,-43,200,100,43,216),(100,-25,202,565,25,216),(100,-42,219,565,42,248.7)]):
    screen('blade sweep',str(i),B(x,X1+400,y,Y1,z,Z1),active)
# A long bar does not start inside the robot.
for dx in [400,240,160,115,80,35,12,1,0]:
    screen('blade insertion',str(dx),blade.translate((dx,0,0)),active)
active.add('tongue')
for s in (-1,1):
    y=36*s
    k='lock_'+str(s)
    screen('axial lock',k,shop[k],active)
    screen('axial bolt pull',k,cyl(100,y,207.5,6.75,195,X),active)
    screen('lock stem',k,cyl(105,y,207.5,3.5,260,X),active)
    screen('grip zone',k,cyl(303,y,207.5,20,105,X),active)
    # Lower tool envelope instead of thick straight handle crossing the top wings.
    # Axial drive via long shaft and restricted-swing right-angle head.
    screen('offset shaft',k,cyl(108.01,y,207.5,4.5,189,X),active)
    screen('offset head',k,cyl(278,y,207.5,8.5,28,X),active)
    for a in [0,10,20,30]:
        for r,lo,hi in [(5,65,207.5),(22,57,162)]:
            q=cyl(292,y,lo,r,hi-lo).rotate((292,y,207.5),(293,y,207.5),s*a)
            screen('offset handle',f'{k} {r} {a}',q,active)
    active.add(k)
for k in sorted(shop.keys()-lockset-{'tongue'}):
    screen('leading stop',k,placed[k],active)
    active.add(k)
for k in sorted(external|pull):
    screen('dock',k,placed[k],active)
    active.add(k)
for y,n in [(-60,'R'),(60,'L')]:
    screen('gate stem',n,cyl(142.6,y,233.5,3,165,X),active)
    screen('gate grip',n,B(145,303,*sorted([45*y/60,77*y/60]),226,285),active)
    screen('gate rectangular refill',n,B(135,304,y-12,y+12,228,282),active-latch)
    for k in ['gate_'+n,'gatebolt_'+n,'stop_front_'+str(int(y/60))]:
        for dx in [.5,2,5,20,60,155]:
            screen('gate exact '+str(dx),k,placed[k].translate((dx,0,0)),active-latch)
    for dy in [0.06,0.08,0.081,0.1]:
        screen('pilot bias',n+str(dy),placed['gate_'+n].translate((0,dy,0)),{'runner_'+n})
    screen('gate low exit',n,B(277,309,*sorted((45*y/60,77*y/60)),85,285),active-latch)
for k,start,r,l in [('stem',-90,1.5,102),('driver',-90,3,85.5),('socket',4.5,4.25,85.5)]:
    screen('keeper',k,cyl(157,start,283,r,l,(0,1,0)),active-{'keeper','keeper_nut'})
for y,dy,dz in [(45,17.55,7.95),(-45,10,5)]:
    for gap in [0,3]:
        screen('plug exit',str(y)+' pad '+str(gap),B(114,325,y-dy-gap,y+dy+gap,370-dz-gap,370+dz+gap),active-{'face_1','face_-1'})
stationary=active-latch-set(moving)
# CAD checks in straight motion at carrier height and through contact transfer.
for k,q in moving.items():
    b=bb[k].copy();b[3]+=405
    for pad in [0,.5,1,1.5]:
        screen('swept '+str(pad),k,box(b+np.array([0,-pad,0,0,pad,pad])),stationary)
    if k=='drawbar':
        for i,(lo,hi)in enumerate([(-95,-61),(-61,61),(61,95)]):
            mask=B(85,180,lo,hi,275,380)
            actual=bbox(q.intersect(mask))
            actual[3]+=405
            screen('split bound',k+str(i),box(actual),stationary)
    for dx,dz in [(160,-.3),(405,-.3),(405,-.5)]:
        a=stationary if dz>-.5 else stationary-set(shop)
        screen('landing '+str(dx)+' '+str(dz),k,q.translate((dx,0,dz)),a)
for k,q in (locks|rearstops).items():
    screen('rear catch',k,q,stationary|(rearstops.keys()-{k}))
    if k in rearstops and k.endswith('shank'):
        y0=25 if '_1_'in k else -25
        for side,probe in [('driver',cyl(279,y0,281,4,110)),('draw',cyl(279,y0,281,7,55))]:
            screen('rear '+side,k,probe,stationary|locks.keys())
            screen('rear '+side+' cargo',k,probe.translate((-405,0,.3)),cargo)
for dx in (405,408,408.2):
    screen('axial front stop',str(dx),body['floor'].translate((dx,0,-.3)),{n for n in shop if n.startswith('front_')})
for dx in (405,401,400.8):
    screen('axial rear stop',str(dx),body['floor'].translate((dx,0,-.3)),set(rearstops))
for k,q in (locks|rearstops).items():
    for p,r in moving.items():
        if overlap(bb[k],bbox(r.translate((405,0,-.3)))):
            screen('rear cross stop',p,r.translate((405,0,-.3)),{k})
for dz in [-.10,0,.10]:
    for dy in [-.2,0,.2]:
        for yaw in [-.30,-.25,-.20,0,.20,.25,.30]:
            q=body['floor'].translate((75,dy,dz)).rotate((232,dy,0),(232,dy,1),yaw)
            screen('75 yaw',f'z{dz} y{dy} a{yaw}',q,stationary)
for dz in [-.1,0,.1,.3,.5]:
    screen('loaded high',str(dz),blade.translate((0,0,dz)),cargo)
write('checks.csv',test)
from collections import Counter
print(Counter(t['mode']for t in test if t['hits']),flush=True)
