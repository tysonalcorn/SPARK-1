"""EE43 compact cases on the exact G42 datum. All solids are original comparison boxes."""
from controlled import *
import cadquery as cq
from collections import Counter
cq.Shape._bool_op.__defaults__=(False,)
source,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
def solid(b):return cq.Shape.importBrep(io.BytesIO(archive(b).read('assembly.brep'))).Solids()
def bounds(s):
    u=s.BoundingBox()
    return (u.xmin,u.ymin,u.zmin,u.xmax,u.ymax,u.zmax)
def box(a,b,c,x,y,z):return cq.Solid.makeBox(x-a,y-b,z-c,(a,b,c))
def inside(v,w):
    return all(v[i]<w[i+3]-1e-6 and w[i]<v[i+3]-1e-6 for i in range(3))
g=archive(input_bytes(source,'SPARK-1-G42-frozen.zip'))
z='studies/g42/results/'
meta=read(input_bytes(source,'parts.csv'))
parts=solid(input_bytes(source,'assembly.zip'))
assert len(meta)==len(parts)==2033
dat={}
for r,v in zip(meta,parts,strict=True):
    u=bounds(v)
    assert max(abs(a-b)for a,b in zip(u,map(float,r['bounds_mm'].split()),strict=True))<.02
    if r['revision']!='L3' and r['module']not in ('01-frame','02-carriers','03-battery'):
        dat[r['position']+'-'+r['id']]=(r['module'],v,u)
assert len(dat)==748
for r,v in zip(read(g.read(z+'adapter.csv')),solid(g.read(z+'Envelope.zip')),strict=True):
    dat['G42-'+r['id']]=('adapter',v,bounds(v))
assert len(dat)==757
checks=[]; hitlog=[]; gauge=[]; solids=[]
def assess(p,kind,d,export=False):
    s=box(*d);hits=[]; n=0
    for k,(group,v,u)in dat.items():
        if not inside(d,u):continue
        n+=1
        q=s.intersect(v)
        if not q.isValid():raise RuntimeError(k)
        vol=sum(b.Volume() for b in q.Solids())
        if vol>1e-5:
            hits.append(group)
            hitlog.append(dict(part=p,condition=kind,obstacle=k,group=group,intersection_mm3=vol))
    agg=' '.join(k+'='+str(m)for k,m in sorted(Counter(hits).items()))
    checks.append(dict(part=p,condition=kind,bounds=' '.join(map(str,d)),targets=len(dat),narrow=n,conflicts=len(hits),adapter=hits.count('adapter'),groups=agg))
    if export:
        # exploded apart in Y. Global origin recovered from shift column.
        shift=400*len(solids)
        solids.append(s.translate((0,shift,0)))
        gauge.append(dict(order=len(solids),part=p,bounds=' '.join(map(str,d)),shift_y=shift,volume=s.Volume()))
for k,(wh,kg,l,w,h,*_) in packs.items():
    for guard in (0,3):
        a=l/2+guard;b=w/2+guard;top=424+h+guard*2
        assess(k,'guard3'if guard else'bare',(-a,-b,424,a,b,top),bool(guard))
    if k in ['N10','N15','N20','H20','G21']:
        # Test 80 mm axial work space beyond the negative X face with two detached 42 mm corridors
        for sign in [-1,1]:
            yc=sign*24
            assess(k,'reach'+str(sign),(-a-80,yc-21,436,-a,yc+21,478))
        # Separate swept segment behind seated pack, no support or cable load assumption
        assess(k,'rear_clearance',(-a-500,-b,424,-a,b,top))
# S43 comparison control. Count nominal positive volumes, no proof from an empty intersection.
assert [r['conflicts']for r in checks if r['part'] in ('N40','N50','N60')]==[36,42,40,42,75,83]
write(dest,'access',checks);write(dest,'witnesses',hitlog);write(dest,'gauges',gauge)
assembly=cq.Compound.makeCompound(solids)
cq.exporters.export(assembly,str(dest/'guarded.step'))
q=cq.importers.importStep(str(dest/'guarded.step')).val()
assert q.isValid() and len(q.Solids())==8 and abs(q.Volume()-assembly.Volume())<.01
print('detached upper screens',[(r['part'],r['condition'],r['conflicts'])for r in checks if r['condition'] in ('guard3','bare')])
