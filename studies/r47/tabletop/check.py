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
print('CAD only. Valid BREP solids and ordered bounds',len(c),len(p))
assert len(c)==27 and len(p)==29
def displace(s,i,dist):
    v=[0]*3;v[i]=dist
    return s.translate(tuple(v))
def sterile(q):
    return {k:s for k,s in q.items() if k.rstrip('0123456789') in ('bolt','washer','keeper') or k in ('railA','railB','sample230','bed')}
railchecks=0
for s,rail,idx in [(c,'railA',0),(c,'railB',3),(p,'sample230',0)]:
    ret=sterile(s)
    for lose in [0,1,2,3]:
        tar={k:y for k,y in ret.items() if k.startswith(('bolt','washer')) and int(k[-1]) in range(idx,idx+3) and int(k[-1])-idx!=lose}
        for i,d in ((0,-.8),(0,.8),(1,-.8),(1,.8),(2,.85)):
            assert hits(displace(s[rail],i,d),tar)
            railchecks+=1
print('Fixed pins. Each of',railchecks,'rail displacements meets at least one bolt or washer.')
assert railchecks==60
for s,name in [(c,'railA'),(p,'sample230')]:
    env={k:y for k,y in sterile(s).items() if k not in (name,'bolt0','washer0','keeper0')}
    env['clear_guard']=s['clear_guard']
    for angle in (.2,.4,.6,.8,.9):
        q=s[name].rotate((160,10,0),(160,10,1),angle)
        left=160*math.sin(math.radians(angle))
        pin=90*math.sin(math.radians(angle)/2)
        clash=hits(q,env)
        if angle>=.8: print(name,'loss 0, yaw',angle,'deg. Free end Y shift',round(-left,5),'mm, remaining pin offset',round(pin,5),'mm. Hits',clash)
        assert bool(clash)==(angle>.8)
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
# Side access in installation order and reverse order.
open_c={k:y for k,y in c.items() if k!='clear_guard'}
for side,origin,direction in [('A',(30,29.51,10),(0,1,0)),('B',(29.51,38,10),(1,0,0))]:
    for d in (4.65,10,19):
        t=cq.Solid.makeCylinder(d/2,185,origin,direction)
        clash=hits(t,open_c)
        early=[k for k in clash if k!='boltB' or side=='B']
        print('Driver',side,d,'mm. In order',early,'both screws present',clash)
        assert bool(early)==(d==19)
        if side=='A':assert 'boltB' in clash
for label,s in [('corner',c),('panel',p)]:
    clean=sterile(s)
    # Nominal 19.5 mm circular socket gauge around keeper, prior to skin and cover.
    for k,part in clean.items():
        if not k.startswith('washer'):continue
        x,y,_=part.Center().toTuple()
        gauge=cq.Solid.makeCylinder(9.75,127.64,(x,y,22.36))
        rest={n:v for n,v in clean.items()if n not in ('keeper'+k[-1],'bolt'+k[-1])}
        assert not hits(gauge,rest)
        if label=='panel' and k=='washer1':
            extra=hits(gauge,{n:v for n,v in s.items() if n.startswith(('section','clear_guard'))})
            print('Middle panel socket late conflicts',extra);assert len(extra)==2
print('All nine early socket gauges clear.')
screen=rows('tolerance')
for r in screen:
    L,leg,lip,depth,tilt,bias=[float(r[k]) for k in ('L','leg','lip','depth','tilt','bias')]
    assert abs(float(r['tip_past_nut'])-(L-leg-lip-depth))<1e-6
    assert abs(float(r['gross_overlap'])-(min(L-leg-lip,depth)+.8))<1e-6
def m(k):return min(float(i[k]) for i in screen)
print('Stack',len(screen),'records. Minimum projection and gross overlap',m('tip_past_nut'),m('gross_overlap'),'mm. Thread lead, seating, actual root geometry and preload unverified.')
assert len(screen)==972

