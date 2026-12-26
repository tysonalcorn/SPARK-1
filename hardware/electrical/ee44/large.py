"""Additional low profile study. Quarantine all original-frame intersections."""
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

# Latest Aegis case held in the larger historical reservation. Move 44 mm to avoid the tray bracket.
# All terminal approaches are approach clearances. They are not routed cable.
items={'N40':bx(-71.5,44,376,191,320,164),'plate':bx(-99,25,562,238,296,3),
   'AM':bx(-100,-62,565,216,96.5,40),'HC':bx(-113,43,565,189,77,36),'B5':bx(-144,128,565,128,60,25)}
for i,q in items.items():
    screen('station',i,q)
    if i=='N40':
        screen('withdraw',i,bx(-321.5,44,376,691,320,164))
        screen('withdraw_plus4',i,bx(-321.5,44,372,699,328,172))
        screen('rear_hands',i,bx(-225,44,392,112,190,116))
    elif i!='plate':
        a=bounds(q)
        screen('rear_work',i,bx(a[0]-33,(a[4]+a[1])/2,a[2],66,a[4]-a[1],a[5]-a[2]+45))
        screen('tool',i,bx((a[3]+a[0])/2,(a[4]+a[1])/2,a[5],a[3]-a[0],a[4]-a[1],90))
for i,a in items.items():
    for j,b in items.items():
        if i<j:assert not a.intersect(b).Solids()
write('large-station',cases);write('large-conflicts',hits)
cq.exporters.export(cq.Compound.makeCompound(list(items.values())),str(out/'large.step'))
print([(r['item'],r['stage'],r['intersections'],r['tray'],r['arm']) for r in cases])
