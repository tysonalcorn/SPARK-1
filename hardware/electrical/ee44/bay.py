"""Original clearance gauges only. No supplier geometry included."""
from common import *
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
L=load('L21-review')
S=load('S43-review')
add=load('S43-L21-review')
E=load('EE43-review')
groups={i['id']:i['group']for i in rows(S.read('studies/s43/results/paired-index.csv'))}
core=zipfile.ZipFile(io.BytesIO(L.read('integration.zip')))
pieces=dict(zip(core.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(core.read('assembly.brep'))).Solids(),strict=True))
assert len(pieces)==1962
G={k:groups.get(k,'new head')for k in pieces if groups.get(k)not in ('02-carriers','03-battery')}
def bx(x,y,z,w,d,h):return cq.Solid.makeBox(w,d,h,(x-w/2,y-d/2,z))
def bounds(q):
    b=q.BoundingBox()
    return [round(x,6)for x in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)]
bb={i:bounds(pieces[i])for i in G}
cases=[];hits=[]
def screen(tag,k,q):
    a=bounds(q);cnt=0;pairs=0;detail={}
    for i,b in bb.items():
        if any(a[j]>=b[j+3]or b[j]>=a[j+3]for j in range(3)):continue
        pairs+=1
        v=sum(abs(u.Volume())for u in q.intersect(pieces[i]).Solids())
        if v>1e-5:
            detail[G[i]]=detail.get(G[i],0)+1
            hits.append(dict(item=k,stage=tag,obstacle=i,system=G[i],overlap_mm3=v))
            cnt+=1
    cases.append(dict(item=k,stage=tag,bounds=' '.join(map(str,a)),retained=len(bb),exact_candidates=pairs,intersections=cnt,
        tray=detail.get('05-tray',0),arm=detail.get('06-arm',0),systems=detail.get('04-systems',0),
        frame=detail.get('01-frame',0),skin=detail.get('08-shell',0),new_head=detail.get('new head',0)))
# Verify transfer units and IDs against direct integration. 5 mm old and 10 mm current not mixed.
prior={r['case']:int(r['contacts'])for r in rows(add.read('bay43.csv'))}
for label,q in [('flat Z460 X0',bx(0,0,380,310,185,160)),('manual height',bx(0,0,0,465,545,365))]:
    screen('reference',label,q)
    assert cases[-1]['intersections']==prior[label]
orig=out/'reference.step'
orig.write_bytes(E.read('hardware/electrical/ee43/results/narrow.step'))
p=cq.importers.importStep(str(orig)).val().Solids()[1]
orig.unlink()
screen('reference','tall plug',p)
assert cases[-1]['intersections']==prior['tall plug']
# Rotate 90 degrees in plan only. Locate guarded forward edge at +40, rear lead assumptions outside.
gauges={};sets=[]
for k,(wh,kg,x,y,z,*_)in packs.items():
    W=y+20; D=x+20; H=z+20
    mid=40-W/2; rear=40-W
    for tag,X,Y,Z,w,d,h in [('centered',0,0,376,x+20,y+20,H),('aft',mid,0,376,W,D,H),
        ('withdraw',mid-250,0,376,W+500,D,H),('tolerance',mid-250,0,372,W+508,D+8,H+8),
        ('mating',rear-58,0,390,112,84,66)]:
        q=bx(X,Y,Z,w,d,h)
        screen(tag,k,q)
        if tag=='aft':gauges[k]=q
    sets.append(dict(pack=k,X_mm=mid,Y_mm=0,Z_mm=376+H/2,kg=kg,case_moment_kgm=kg*mid/1000,
      aft_edge=rear,fore_edge=40,radial_margin_mm=232.5+rear,mating_rear_edge=rear-114,
      charge_load_reserved=112,protected_gap_over365=11,over357=19,above_pack_mm=499-(376+H)))
# Signal and terminal access above the low plane. Cold access envelopes for N25.
panel={'AM':bx(-63,-91,506,216,96.5,40),'HC':bx(-76,28,506,189,77,36),'B5':bx(-106,123,506,128,60,25)}
assembly={'N25':gauges['N25'],**panel}
for k,v in panel.items():
    screen('placed',k,v)
    a=bounds(v)
    screen('terminal',k,bx(a[3]+33,(a[4]+a[1])/2,a[2],66,a[4]-a[1],a[5]-a[2]+45))
    screen('tool',k,bx((a[3]+a[0])/2,(a[4]+a[1])/2,a[5],a[3]-a[0],a[4]-a[1],90))
# Modified cassette and adapter are not designed. Compare internal reservations separately.
for k,s in assembly.items():
    for n,t in assembly.items():
        if k<n:assert s.distance(t)>1
cq.exporters.export(cq.Compound.makeCompound(list(assembly.values())),str(out/'reservations.step'))
write('bay',cases);write('clashes',hits);write('reservation',sets)
print('envelope comparisons',len(cases),'hit rows',len(hits),'retained',len(G))
