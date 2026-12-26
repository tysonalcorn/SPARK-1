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

assembly={};guards=[];breaks=[]
for k in ('N25','N30'):
    _,kg,l,w,h,*_=packs[k]
    aft=20-w
    # +20 mm away from negative-Y tray fasteners. Include service tool for two separated receptacles.
    q=bx(40-(w+20)/2,20,376,w+20,l+20,h+20)
    screen('relocated',k,q)
    screen('straight_service',k,bx(40-(w+20+500)/2,20,376,w+20+500,l+20,h+20))
    screen('grow_4',k,bx(40-(w+20+500)/2,20,372,w+28+500,l+28,h+28))
    screen('gloved_rear',k,bx(aft-58,20,390,112,190,66))
    if k=='N25':assembly[k]=q
    guards.append(dict(pack=k,aft_edge=aft,mid_x=(40+aft)/2,mid_y=20,center_z=376+(h+20)/2,added_lateral_kgm=.020*kg,mount_gap_365=11,
      gloved_rear=aft-114,overhang_beyond_oem=-(aft-114)-232.5))
assembly.update({'plate':bx(-99,25,500,238,296,3),'AM':bx(-100,-62,503,216,96.5,40),
  'HC':bx(-113,43,503,189,77,36),'B5':bx(-144,128,503,128,60,25)})
for name,q in assembly.items():
    if name=='N25':continue
    screen('plate_or_supply',name,q)
    a=bounds(q)
    if name!='plate':
        screen('rear_exit',name,bx(a[0]-33,(a[4]+a[1])/2,a[2],66,a[4]-a[1],a[5]-a[2]+45))
        screen('tool',name,bx((a[3]+a[0])/2,(a[4]+a[1])/2,a[5],a[3]-a[0],a[4]-a[1],90))
for i,q in assembly.items():
    for j,p in assembly.items():
        if i>=j:continue
        dp=q.distance(p)
        breaks.append(dict(member1=i,member2=j,separation_mm=dp,contact_expected=int('plate' in (i,j)and 'N25' not in(i,j))))
for row in cases:
    print(row['item'],row['stage'],row['intersections'],row['tray'],row['arm'])
write('service',cases);write('service-conflicts',hits);write('service-zones',guards);write('station-spacing',breaks)
cq.exporters.export(cq.Compound.makeCompound(list(assembly.values())),str(out/'service.step'))
