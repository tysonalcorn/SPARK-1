"""S36 battery and controller interface gauges. No load or tooling release."""
import sys,hashlib,csv
from pathlib import Path
import io,zipfile
import cadquery as cq
import numpy as np
assert __debug__
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
s36,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=False)
assert digest(s36/'Fixed.zip')=='73d5eba59e4301e372f40cbade239a43be0d7d26586455aa50f1f54d8561a9d6'
assert digest(s36/'installed.csv')=='4e8cd04508dbd3688e48d14b34fbe828a74eb1c071c9432ab1129ca24ade765e'
assert digest(s36/'hardware.csv')=='45b51c99799e37d32ba837208529900d9828f44d6e2ec24efaac1b7ed43e8c6c'
def bounds(s):
    b=s.BoundingBox()
    return np.array((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
rows=list(csv.DictReader((s36/'installed.csv').open()))
take={r['id'] for r in csv.DictReader((s36/'hardware.csv').open())}
cq.Shape._bool_op.__defaults__=(False,)
with zipfile.ZipFile(s36/'Fixed.zip') as z:
    body=dict(zip([r['id'] for r in rows],cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
for row in rows:
    assert np.max(abs(bounds(body[row['id']])-np.fromstring(row['bounds'],sep=' ')))<.001
v={k:q for k,q in body.items() if k!='N40_keepout'}
assert len(v)==2232 and len(body)==2233
def write(name,cols,rows):
    with (out/(name+'.csv')).open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(cols.split()+['release'])
        for r in rows:
            assert len(cols.split())==len(r)
            writer.writerow(list(r)+[0])
leaf={k for k in v if k.startswith(('T8_L1_leaf','T9_L1_leaf'))}
leaf.add('S36_apron')
assert len(leaf)==9
bb={k:bounds(q) for k,q in v.items()}
report=[]
pairs=[]
def trybox(tag,stage,x,y,z,l,w,h,omit=()):
    a=np.array([x,y-w/2,z])
    b=a+[l,w,h]
    tst=cq.Solid.makeBox(l,w,h,tuple(a))
    near=100
    count=hits=0
    who=''
    for k,q in v.items():
        if k in omit: continue
        count+=1
        lim=bb[k]
        d=np.max(np.maximum(lim[:3]-b,a-lim[3:]))
        if d>near: continue
        dist=tst.distance(q)
        if dist<near: near,who=dist,k
        if d<=0 and dist<.0001:
            vol=sum(abs(p.Volume()) for p in tst.intersect(q).Solids()) if d<-.00001 else 0
            pairs.append([tag,stage,k,round(vol,5)])
            hits+=vol>1e-5
    report.append([tag,stage,x,y,z,l,w,h,count,hits,round(near,5),who or '100mm_or_more'])
def block(x,y,z,L,W,H):
    return cq.Solid.makeBox(L,W,H,(x,y,z))
def rod(x,y,z,d,h):
    return cq.Solid.makeCylinder(d/2,h,(x,y,z))

assert digest(s36/'leads.zip')=='ead1acac312a0aa033e4d5be6a68c1ba42f7a117c099cb5fd04fb932235df5f0'
with zipfile.ZipFile(s36/'leads.zip') as z:
    leads=cq.Shape.importBrep(io.BytesIO(z.read('leads.brep'))).Solids()
assert len(leads)==4
leads.sort(key=lambda p:p.Center().y)
assert all(abs(bounds(p)[2]-207)<.01 for p in leads)
gauges={
 'SB50_25':block(203.45,-65.65,328,35.1,131.3,15.9),
 'PP45_25':block(212.6,-45.6,288,16.8,91.2,8.4),
 'SB50_under':block(21.7,-27.55,202.05,81.3,35.1,15.9),
 'PP45_under':block(61.8,1.6,205.8,41.2,16.8,8.4),
 'SB50_cross':block(85.45,-65.65,202.05,35.1,131.3,15.9),
 'PP45_cross':block(130,-45.6,205.8,16.8,91.2,8.4),
}
probe=[]
for name,solid in list(gauges.items())+[('tail_'+str(int(round(q.Center().y))),q) for q in leads]:
    d=bounds(solid)
    for k,q in list(v.items())+([] if name in gauges else list(gauges.items())):
        b=bb[k] if k in bb else bounds(q)
        if max(np.max(b[:3]-d[3:]),np.max(d[:3]-b[3:]))>=-1e-6:continue
        cut=sum(abs(s.Volume())for s in solid.intersect(q).Solids())
        if cut>1e-5:probe.append([name,k,round(cut,5)])
write('tails','test clash intersection_mm3',probe)
# Candidate reserve after apron lift. Existing larger apron remains a hard exclusion in use.
trybox('saddle','open',196,0,313,54,162,45,leaf)
trybox('saddle','shut',196,0,313,54,162,45)
write('relief','name test X0 Ycenter Z0 depth width height neighbors clashes near_mm nearest',report)
