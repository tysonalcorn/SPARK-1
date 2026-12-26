from pathlib import Path
import sys,csv,hashlib,io,zipfile,cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
root,g,geo,out=map(Path,sys.argv[1:])
def verify(p,h):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    return p
idx=list(csv.DictReader(verify(root/'tower.csv','fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430').open()))
with zipfile.ZipFile(verify(root/'tower.zip','defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329'))as z:
    tower=dict(zip([r['id']for r in idx],cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert len(tower)==348
B={r['id']:list(map(float,r['bounds'].split()))for r in idx}
idx2=list(csv.DictReader(verify(g/'Cradle.csv','9a65e212fd09bdefeb3967a533113ec61de9e4452c7c60a22633ad35911aa1cd').open()))
with zipfile.ZipFile(verify(g/'Cradle.zip','4002ec7b09bd00bfc012a7f04bbad13ea0e1030a37e2f8fd4da5076ade97e687'))as z:
    add=dict(zip([r['id']for r in idx2],cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert set(tower)&set(add)=={'T_interface'}
tower.update(add)
B.update({r['id']:list(map(float,r['bounds'].split()))for r in idx2})
assert len(tower)==443
out.mkdir(exist_ok=True)
def loadfile(k):
    s=cq.Shape.importBrep(str(geo/(k+'.brep'))).Solids()
    return dict(zip([r['part']for r in csv.DictReader((geo/(k+'.csv')).open())],s,strict=True))
P=loadfile('station');J=loadfile('tools')
# Keep only solid blanks. The two interrupted stubs end at the z244 datum.
for name in ('positive','negative'):
    P[name]=P[name].intersect(cq.Solid.makeBox(80,80,60,(-10,60,244))).Solids()[0]
longtails=dict(P)
for k in ('tail23','tail33'):
    P[k]=P[k].intersect(cq.Solid.makeBox(80,80,20,(-10,60,378))).Solids()[0]
def snapshot(name,q):
    c=cq.Compound.makeCompound(list(q.values()))
    cq.exporters.export(c,str(out/(name+'.step')))
    reread=cq.importers.importStep(str(out/(name+'.step'))).val()
    assert c.isValid()and reread.isValid()and len(q)==len(reread.Solids())and abs(c.Volume()-reread.Volume())<.01
    for k,v in q.items():
        for n,s in list(q.items())[:list(q).index(k)]:
            if v.distance(s)<1e-6:assert sum(abs(y.Volume())for y in v.intersect(s).Solids())<1e-6,(k,n)
    return [[name,i,k,round(t.Volume(),5),0]for i,(k,t)in enumerate(q.items(),1)]
def pose(z,keepers):
    U={n:t.translate((0,0,z)) if n in ('tail23','tail33','plug')else t for n,t in P.items()}
    return U|{k:J[k]for k in keepers}
rec=snapshot('inert',P)+snapshot('open',pose(40,['pin26','pin29','barrel_high']))+snapshot('parked',pose(33,['pin26','pin29']))
with (out/'states.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('state index id mm3 release'.split());w.writerows(rec)
# Test finite final engagement travel only. Slot nuts are preloaded and excluded.
# Actual electrical mating is deliberately not represented.
records=[]
for delta in range(0,51,2):
    for name,shape in longtails.items():
        if name.startswith(('washer','seat','nut')): continue
        t=shape.translate((0,-delta,0))
        bb=t.BoundingBox(); a=bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax
        hits=[];gap=2.
        for key,v in B.items():
            if any(a[i]>=v[i+3]+2 or v[i]>=a[i+3]+2 for i in range(3)):continue
            z=tower[key];dist=t.distance(z);gap=min(dist,gap)
            if dist<1e-6 and sum(abs(y.Volume())for y in t.intersect(z).Solids())>1e-6:hits.append(key)
        records.append([delta,name,len(hits),' '.join(hits),round(gap,5),0])
with (out/'seat.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('minus_y_mm id hits names gap_capped2 release'.split());w.writerows(records)
print(len(rec),len(records),[r for r in records if r[2]][:4])

# Conservative rectangular unions for revised movements of the inert pieces.
# Enter from -X, stop at Y-50, advance +Y to the seat. Preload slot nuts separately.
test=[]
for k,t in P.items():
    if k.startswith('nut'):continue
    bb=t.BoundingBox()
    for phase,move in ([('screw_rear',(-440,-105,0)),('screw_advance',(0,-105,0))]if k.startswith(('seat','washer'))else [('rear',(-440,-50,0)),('advance',(0,-50,0))]):
        xmin=bb.xmin+move[0]; ymin=bb.ymin+move[1]
        ymax=bb.ymax+(move[1]if move[0]else 0)
        unit=cq.Solid.makeBox(bb.xmax-xmin,ymax-ymin,bb.zlen,(xmin,ymin,bb.zmin))
        a=xmin,ymin,bb.zmin,bb.xmax,ymax,bb.zmax
        hits=[];gap=2.
        for key,v in B.items():
            if any(a[i]>=v[i+3]+2 or v[i]>=a[i+3]+2 for i in range(3)):continue
            z=tower[key];dist=unit.distance(z);gap=min(dist,gap)
            if dist<1e-6 and sum(abs(y.Volume())for y in unit.intersect(z).Solids())>1e-6:hits.append(key)
        test.append([phase,k,len(hits),' '.join(hits),round(gap,5),0])
with (out/'entry.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('phase id hits names gap_capped2 release'.split());w.writerows(test)
print('entry exceptions', [q for q in test if q[2]])
# Retain coarse sweep above as a negative control. Center the transfer and partition
# the wall at x46, screw at y112.2, to remove fictitious solid corners.
def parts(k,t):
    if k=='cradle':
        return [t.intersect(cq.Solid.makeBox(36,80,145,(10,70,285))),
                t.intersect(cq.Solid.makeBox(36,80,145,(46,70,285)))]
    if k.startswith('seat'):
        return [t.intersect(cq.Solid.makeBox(20,3.2,80,(50,109,310))),
                t.intersect(cq.Solid.makeBox(20,10,80,(50,112.2,310)))]
    return [t]
test=[]
for k,t in P.items():
    if k.startswith('nut'):continue
    units=parts(k,t)
    assert abs(sum(v.Volume()for v in units)-t.Volume())<1e-4
    for j,s in enumerate(units):
        bb=s.BoundingBox()
        for phase in ('rear','advance'):
            start=bb.xmin-(440 if phase=='rear'else 0)
            y0=bb.ymin-105
            y1=bb.ymax-(105 if phase=='rear'else 0)
            a=start,y0,bb.zmin,bb.xmax,y1,bb.zmax
            outer=cq.Solid.makeBox(bb.xmax-start,y1-y0,bb.zlen,(start,y0,bb.zmin))
            hits=[];gap=2.
            for key,v in B.items():
                if any(a[i]>=v[i+3]+2 or v[i]>=a[i+3]+2 for i in range(3)):continue
                z=tower[key];gap=min(gap,outer.distance(z))
                if sum(abs(y.Volume())for y in outer.intersect(z).Solids())>1e-5:hits.append(key)
            test.append([phase,k,j,len(hits),' '.join(hits),round(gap,5),0])
with (out/'center.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('phase id partition hits names gap_capped2 release'.split());w.writerows(test)
print('center exceptions', [q for q in test if q[3]])
