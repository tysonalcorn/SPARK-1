"""S44 detached seat inspection envelope in mm. No release. CadQuery 2.7."""
from pathlib import Path
import hashlib, io, zipfile, csv, sys, tempfile, math
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
src=Path(sys.argv[1])
dest=Path(__file__).resolve().parent
def pinned(name,h):
    a=(src/name).read_bytes()
    assert hashlib.sha256(a).hexdigest()==h
    return a
names=list(csv.DictReader(io.StringIO(pinned('results/panel43.csv','7667473f83257171a393b60c4e7dd24dd98408efbe13e7ded6877da380bb8405').decode())))
z=zipfile.ZipFile(io.BytesIO(pinned('results/panel43.zip','e78e89ecf7a944872850b0a461182d17374bca303d9d14270a534c954571ee99')))
parts=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
assert len(names)==len(parts)==29
p={}
for row,q in list(zip(names,parts))[:18]:
    assert abs(q.Volume()-float(row['mm3']))<.001 and q.isValid()
    p[row['id']]=q
rail=p['sample230']
def B(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def C(x,y,z,r,L,axis=(0,0,1)):return cq.Solid.makeCylinder(r,L,(x,y,z),axis)
def bar(x,y,r,l):return C(x,y,23.65,r,l,(0,1,0))
# One enclosed well with a continuous floor and end returns.
base=B(-12,-24,-5,242,44,0).fuse(B(-6,-6,0,236,26,30)).cut(B(-.6,-.5,0,230.6,20.5,31)).clean()
bars={}
for i,x in enumerate((12,38,192,218)):
    base=base.cut(bar(x,-7,3.15,34))
    bars[f'bar{i}']=bar(x,-6.15,3,32.30).fuse(bar(x,-8.15,5,2),bar(x,26.15,5,2)).clean()
# Single hollow hood with continuous flange. Broad through-fastener envelopes only.
hood=B(-10,-22,0,240,42,4).fuse(B(-10,-12,4,240,32,62)).cut(B(-7,-9,-1,237,29,59)).clean()
locks={};stations=[(x,y)for x in (14,216)for y in (-16.5,36.5)]
for i,(x,y) in enumerate(stations):
    bore=C(x,y,-6,2.8,12);base=base.cut(bore);hood=hood.cut(bore)
    locks[f'post{i}']=C(x,y,-12,2.5,16).fuse(C(x,y,4,4.25,5)).clean()
    locks[f'nut{i}']=C(x,y,-10,4.65,5).cut(C(x,y,-11,2.5,7))
s=p|dict(well=base)|bars|dict(hood=hood)|locks
def save(fname,rows):
    with (dest/fname).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def overlap(a,b):
    p1,p2=a.BoundingBox(),b.BoundingBox()
    if any(getattr(p1,i+'max')<=getattr(p2,i+'min')+1e-7 or getattr(p2,i+'max')<=getattr(p1,i+'min')+1e-7 for i in 'xyz'):return 0.
    return sum(abs(h.Volume()) for h in a.intersect(b).Solids())
rows=[]
def check(label,subject,q,targets,expected=False):
    hits={k:t for k,v in targets.items() if (t:=overlap(q,v))>1e-5}
    rows.append(dict(case=label,subject=subject,targets=len(targets),interference=' '.join(hits),sum_pair_mm3=round(sum(hits.values()),6),expect_hit=int(expected),release=0))
    assert bool(hits)==expected,rows[-1]
for i,(n,q) in enumerate(s.items()):
    assert q.isValid() and len(q.Solids())==1
    check('seated',n,q,dict(list(s.items())[:i]))
# The shop would require separate primary support through this entire interval.
for dz in (75,45,30,20,10,3,1,.25,0):
    check('unbarred seat vertical transit',dz,cq.Compound.makeCompound(list(p.values())).translate((0,0,dz)),{'well':base})
# Undeformed shank path over full width. Upsetting and bucking tooling excluded.
for i,x in enumerate((12,38,192,218)):
    check('shank path before second head',i,bar(x,-56,3,120),p|dict(well=base))
for dz in (0,.5,2,5,15,25,50,65,90):
    check('hood off and on',dz,hood.translate((0,0,dz)),p|dict(well=base)|bars)
for i,(x,y) in enumerate(stations):
    check('top before separate support release',i,C(x,y,9.01,3,100),s)
    check('underside before separate support release',i,C(x,y,-100,6.5,94.99),{k:v for k,v in s.items()if k not in (f'post{i}',f'nut{i}')})
for k,v in p.items():
    if k.endswith('M3') or k.startswith('spacer_M5'):
        a=v.BoundingBox()
        targets={n:b for n,b in p.items() if k.endswith('M3') or not n.startswith(('T9','section'))}
        check('panel after bars' if k.endswith('M3') else 'backing before panel',k,C((a.xmin+a.xmax)/2,10,a.zmax+.01,2.8 if k.endswith('M3') else 4.75,100),targets|bars|dict(well=base))
for absent in ('none',*bars):
    # No hood credit. Upward bar float at a transverse extreme of the bore.
    t={n:b.translate((0,0,.15)) for n,b in bars.items() if n!=absent}|dict(well=base)
    for d in ((.65,0,0),(-.65,0,0),(0,.55,0),(0,-.55,0),(0,0,-.05),(0,0,.85)):
        check('bar missing '+absent,str(d),rail.translate(d),t,True)
    for x,deg in ((0,-.30),(230,.30)):
        check('pitch about opposite floor end '+absent,str(x),rail.rotate((x,0,0),(x,1,0),deg),t,True)
for i in range(4):
    check('hood lift with post pair absent',i,hood.translate((0,0,.2)),{k:v for k,v in locks.items()if not k.endswith(str(i))},True)
check('negative control before bars','lift',rail.translate((0,0,35)),{'well':base})
check('negative control before bars','tip',rail.rotate((0,0,0),(0,1,0),-.30),{'well':base})
save('checks.csv',rows)
save('order.csv',[dict(id=k,mm3=round(v.Volume(),5),origin='panel43' if k in p else 'new gauge',release=0) for k,v in s.items()])
with tempfile.TemporaryDirectory(dir=dest) as tmp:
    path=Path(tmp)/'seat.step'
    cq.exporters.export(cq.Compound.makeCompound([v.Solids()[0] for v in s.values()]),str(path))
    imported=cq.importers.importStep(str(path)).val().Solids()
    for (n,q),r in zip(s.items(),imported,strict=True):
        assert r.isValid() and abs(q.Volume()-r.Volume())<.1 and (q.Center()-r.Center()).Length<.005,(n,r.isValid(),q.Volume(),r.Volume(),(q.Center()-r.Center()).Length)
    with zipfile.ZipFile(dest/'seat.zip','w',zipfile.ZIP_DEFLATED) as f:f.write(path,'seat.step')
print(len(s),len(rows),sum(r['targets']for r in rows))
