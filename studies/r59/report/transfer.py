"""Independent EE57 STEP contact witness. Pass the full study's ee57 folder. Requires CadQuery 2.7.0."""
import csv,sys,math
from pathlib import Path
import cadquery as cq
p=Path(sys.argv[1])
def tab(n):return list(csv.DictReader((p/'tables'/(n+'.csv')).open()))
def load(n):
    s=[z for obj in cq.importers.importStep(str(p/(n+'.step'))).vals()for z in obj.Solids()]
    parts={}
    for x,r in zip(s,tab(n),strict=True):
        b=x.BoundingBox()
        assert x.isValid() and abs(x.Volume()-float(r['volume']))<.01
        assert max(abs(q-w)for q,w in zip([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax],map(float,r['bounds'].split())))<.001
        parts[r['id']]=x
    print(n,len(s),'identified solids')
    return parts
start=load('installed57');finish=load('withdrawn57');g=load('fixture57')
for k,sgn,T,pan in [('D',1,205,'D_sled'),('U',-1,265,'U_pan')]:
    mats=[i for i in finish if i.startswith(k+'_') or k=='D'and not i.startswith('U_')]
    for key in mats:
        assert (finish[key].Center()-start[key].Center()-cq.Vector(0,sgn*T,0)).Length<.001
    x=finish[pan]
    a=x.BoundingBox()
    origin=(a.ymax+a.ymin)*.5
    print(k,len(mats),'final tray y',a.ymin,a.ymax)
    rail=g[k+'__left'];backup=g[k+'__backup1']
    c=x.Center()
    for j in ['left','right','backup1','backup2']:
        y=g[k+'__'+j];drop=1. if j.startswith('backup')else 0.
        assert x.translate((0,0,-drop)).intersect(y).Volume()<.00001
        area=x.translate((0,0,-drop-.01)).intersect(y).Volume()/.01
        print(j,'engaged at drop %.2f mm, projected first .01 mm area %.2f mm2'%(drop,area))
    r=next(i for i in tab('collisions') if i['rail']==k and i['case'].startswith('nose') and i['struck']==k+'__left' and i['item']==pan and int(i['mm'])==T)
    base=(282. if k=='D'else 342.)
    b=sgn*(base-14)
    angle=float(r['case'][4:])
    hit=x.rotate((0,b,211),(1,b,211),angle).intersect(rail).Volume()
    assert abs(hit-float(r['volume']))<.0001
    print('rail tilt overlap %.4f mm3 at %.2f degrees'%(hit,angle))
    # If both primary support rails are absent at full extraction, the earliest possible tilted edge reaches backup.
    edge=max(abs(b-a.ymin),abs(b-a.ymax))
    theta=math.degrees(math.asin(1./edge))
    print('tilt using 1 mm backup gap at tray edge %.5f degrees, maximum angular envelope only'%theta)
    for offset in [0,1]:
        t=theta+offset*.01
        print('  backup tilt %.4f degrees: %.6f mm3 overlap'%(t,x.rotate((0,b,211),(1,b,211),math.copysign(t,angle)).intersect(backup).Volume()))
    print('pack center reaches external bank mm',round(base-abs(start['pack_in_foam'if k=='D'else 'U_foam'].Center().y),2))
print('No reaction or independent support qualification. Each contact check isolates the corresponding witness.')

