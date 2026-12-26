"""S43 digital checks. Run python3 -B tabletop/check.py at the review root with CadQuery 2.7."""
from pathlib import Path
import csv, hashlib, io, zipfile, math
import cadquery as cq

raw=Path('inputs/SPARK-1-S43-review.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f'
archive=zipfile.ZipFile(io.BytesIO(raw))
def read(n):
    return archive.read('studies/s43/results/'+n)
def rows(n):
    return list(csv.DictReader(io.StringIO(read(n+'.csv').decode())))
def bounds(s):
    b=s.BoundingBox()
    return [(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)]
def overlap(a,b):
    return sum(abs(p.Volume()) for p in a.intersect(b).Solids())
def hits(a,items):
    aa=bounds(a)
    return [k for k,b in items.items() if all(min(t,w)-max(s,v)>1e-6 for (s,t),(v,w) in zip(aa,bounds(b))) and overlap(a,b)>1e-7]
def assembly(n):
    z=zipfile.ZipFile(io.BytesIO(read(n+'.zip')))
    solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    parts={}
    for row,s in zip(rows(n),solids,strict=True):
        a=[x[0] for x in bounds(s)]+[x[1] for x in bounds(s)]
        assert s.isValid() and max(abs(i-j) for i,j in zip(a,map(float,row['bounds'].split())))<1e-4
        parts[row['id']]=s
    return parts
c,p=assembly('corner43'),assembly('panel43')

import tempfile
g=Path('inputs/SPARK-1-G43-frozen.zip').read_bytes()
assert hashlib.sha256(g).hexdigest()=='ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd'
z=zipfile.ZipFile(io.BytesIO(g))
def load(f):return z.read('studies/g43/results/'+f)
with tempfile.TemporaryDirectory(dir='tabletop') as temp:
    st=Path(temp)/'g.step'
    st.write_bytes(load('service-gauge.step'))
    records=cq.importers.importStep(str(st)).val().Solids()
    gauge={}
    for row,shape in zip(csv.DictReader(io.StringIO(load('jig.csv').decode())),records,strict=True):
        assert shape.isValid() and abs(shape.Volume()-float(row['mm3']))<.01
        gauge[row['id']]=shape
assert len(gauge)==13
print('G43 substituted, 13 valid STEP bodies. S43 rails and hardware from ordered BREP.')
def replace(old,idx):
    new={k:s for k,s in old.items() if k!='bed' and not (k.startswith(('bolt','washer','keeper')) and k[-1].isdigit())}
    holder={k:s for k,s in gauge.items() if k=='plate' or int(k[-1])<idx}
    for v in new.values():assert not hits(v,holder)
    print('Nominal interface comparisons clear',len(holder)*len(new))
    return new|holder
c,p=replace(c,6),replace(p,3)
for s,name in [(c,'railA'),(p,'sample230')]:
    env={k:y for k,y in s.items() if k in ('plate','clear_guard','railB') or (k.startswith(('shoulder','collar')) and k[-1]!='0')}
    for angle,h in ((.8,.95),(.9,0),(0,1.05)):
        q=s[name].rotate((160,10,0),(160,10,1),angle).translate((0,0,h))
        found=hits(q,env)
        print(name,'station 0 missing, yaw deg',angle,'Z mm',h,'tip shift mm',round(160*math.sin(math.radians(angle)),4),'hits',found)
        assert bool(found)==(angle>.8 or h>1)
# A nut sweep is its complete external end profile filled and extruded
# parallel to the slot. A swept prism contains every intermediate pose.
for side in 'AB':
    name='nut'+side
    axis=0 if side=='A' else 1
    item=c[name]
    env={k:s for k,s in c.items() if k not in (name,'bolt'+side)}
    lo,hi=bounds(item)[axis]
    face=max(item.Faces(),key=lambda f:f.Center().toTuple()[axis])
    assert abs(face.Center().toTuple()[axis]-hi)<1e-5
    end=(241 if side=='A' else 261)
    ext=[0,0,0];ext[axis]=end-lo
    prism=cq.Solid.extrudeLinear(face.outerWire(),[],tuple(ext)).translate(tuple(-(hi-lo) if i==axis else 0 for i in range(3)))
    assert sum(abs(t.Volume()) for t in item.cut(prism).Solids())<1e-6
    clash=hits(prism,env)
    print(name,'with mating screw absent, full axial sweep',round(end-hi,3),'mm, clear beyond rail by 1 mm. Hits',clash)
    assert not clash
print('No restraint or strength rating. Tool access and end capture remain open.')
# Recheck the 54 listed approach cases from measured STEP shoulder axes.
X=list(csv.DictReader(io.StringIO(load('approach.csv').decode())))
assert len(X)==54
guardhit=0
for test in X:
    scene=c if test['case']=='corner43' else p
    j=test['position']
    gx,gy,gz=bounds(gauge['shoulder'+j])
    active={k:q for k,q in scene.items() if k not in gauge and not (test['phase']=='before skin' and k.startswith(('section_','T9_')))}
    end=155 if test['sweep']=='driver' else 74
    tool=cq.Solid.makeCylinder(.5*float(test['d_mm']),end-gz[1],(sum(gx)*.5,sum(gy)*.5,gz[1]))
    guardhit+=bool(hits(tool,{'clear_guard':active.pop('clear_guard')}))
    h=hits(tool,active)
    assert len(h)==int(test['hits'])
    if h:print('G43 blocked',j,test['phase'],test['sweep'],test['d_mm'],h)
print('Rechecked STEP-registered approaches with clear guard removed',len(X),'blocked by guard if present',guardhit)
